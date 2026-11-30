#!/usr/bin/env python3
"""Read-only Mac storage audit helpers for large folders, duplicates, and short videos."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat as stat_module
import subprocess
import sys
from collections import defaultdict


VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".avi", ".mts", ".m2ts", ".webm"}
DEFAULT_OVERVIEW_PATHS = (
    "~/Desktop",
    "~/Documents",
    "~/Downloads",
    "~/Movies",
    "~/Pictures",
    "~/Music",
    "~/Library",
    "~/Applications",
    "/Applications",
)


def human_bytes(value: int) -> str:
    size = float(value)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if size < 1024 or unit == "TiB":
            return f"{size:.1f} {unit}"
        size /= 1024
    raise AssertionError("unreachable")


def resolve_roots(raw_paths: list[str]) -> list[Path]:
    roots: list[Path] = []
    for raw in raw_paths:
        path = Path(raw).expanduser().resolve()
        if not path.exists():
            print(f"ERROR\tmissing path\t{path}", file=sys.stderr)
            continue
        roots.append(path)
    if not roots:
        raise SystemExit("No valid paths were provided.")
    return roots


def walk_files(roots: list[Path], extensions: set[str] | None = None):
    seen: set[tuple[int, int]] = set()
    for root in roots:
        if root.is_file():
            candidates = [root]
        else:
            candidates = []
            for directory, dirnames, filenames in os.walk(root, followlinks=False):
                dirnames[:] = [name for name in dirnames if name != ".git"]
                candidates.extend(Path(directory) / name for name in filenames)
        for path in candidates:
            if path.is_symlink():
                continue
            if extensions is not None and path.suffix.lower() not in extensions:
                continue
            try:
                stat_result = path.stat()
            except OSError as exc:
                print(f"ERROR\tstat\t{path}\t{exc}", file=sys.stderr)
                continue
            dataless_flag = getattr(stat_module, "SF_DATALESS", 0)
            if dataless_flag and stat_result.st_flags & dataless_flag:
                print(f"CLOUD_PLACEHOLDER_REVIEW\t{path}", file=sys.stderr)
                continue
            identity = (stat_result.st_dev, stat_result.st_ino)
            if identity in seen:
                continue
            seen.add(identity)
            yield path, stat_result.st_size


def directory_size(path: Path, timeout_seconds: float) -> int | None:
    try:
        result = subprocess.run(
            ["du", "-sk", str(path)],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        if not lines:
            raise ValueError("du returned no size")
        if result.returncode != 0:
            print(f"PARTIAL_REVIEW\t{path}\tmacOS denied part of this folder", file=sys.stderr)
            return None
        return int(lines[-1].split()[0]) * 1024
    except subprocess.TimeoutExpired:
        print(
            f"TIMEOUT_REVIEW\t{path}\texceeded {timeout_seconds:g}s",
            file=sys.stderr,
        )
        return None
    except (OSError, ValueError) as exc:
        print(f"ERROR\tdu\t{path}\t{exc}", file=sys.stderr)
        return None


def command_overview(args: argparse.Namespace) -> int:
    usage = shutil.disk_usage("/System/Volumes/Data")
    print(f"DISK\ttotal\t{human_bytes(usage.total)}")
    print(f"DISK\tused\t{human_bytes(usage.used)}")
    print(f"DISK\tfree\t{human_bytes(usage.free)}")

    requested = args.paths or [
        raw for raw in DEFAULT_OVERVIEW_PATHS if Path(raw).expanduser().exists()
    ]
    paths = resolve_roots(requested)
    rows: list[tuple[int, Path]] = []
    for path in paths:
        size = directory_size(path, args.timeout_seconds)
        if size is not None:
            rows.append((size, path))
    for size, path in sorted(rows, reverse=True):
        print(f"PATH\t{human_bytes(size)}\t{path}")
    return 0


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def command_duplicates(args: argparse.Namespace) -> int:
    roots = resolve_roots(args.paths)
    minimum = int(args.min_size_mb * 1024 * 1024)
    extensions = None
    if args.extensions:
        extensions = {
            item if item.startswith(".") else f".{item}"
            for item in (part.strip().lower() for part in args.extensions.split(","))
            if item
        }

    by_size: dict[int, list[Path]] = defaultdict(list)
    for path, size in walk_files(roots, extensions):
        if size == 0:
            print(f"ZERO_BYTE_REVIEW\t{path}", file=sys.stderr)
        elif size >= minimum:
            by_size[size].append(path)

    by_hash: dict[str, list[tuple[int, Path]]] = defaultdict(list)
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        for path in paths:
            try:
                by_hash[sha256_file(path)].append((size, path))
            except OSError as exc:
                print(f"ERROR\thash\t{path}\t{exc}", file=sys.stderr)

    groups = [items for items in by_hash.values() if len(items) > 1]
    groups.sort(key=lambda items: items[0][0], reverse=True)
    for index, items in enumerate(groups, start=1):
        size = items[0][0]
        digest = sha256_file(items[0][1])
        print(f"DUPLICATE_GROUP\t{index}\t{human_bytes(size)} each\tsha256={digest}")
        for _, path in items:
            print(f"FILE\t{path}")
    print(f"SUMMARY\tduplicate_groups\t{len(groups)}")
    return 0


def video_duration(path: Path) -> float | None:
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
        return float(result.stdout.strip())
    except (OSError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None


def command_short_videos(args: argparse.Namespace) -> int:
    if shutil.which("ffprobe") is None:
        raise SystemExit("ffprobe is required for short-video auditing.")
    roots = resolve_roots(args.paths)
    candidates = 0
    unreadable = 0
    for path, size in walk_files(roots, VIDEO_EXTENSIONS):
        if size == 0:
            unreadable += 1
            print(f"UNREADABLE_ZERO_BYTE\t{path}")
            continue
        duration = video_duration(path)
        if duration is None:
            unreadable += 1
            print(f"UNREADABLE_REVIEW\t{human_bytes(size)}\t{path}")
        elif duration < args.seconds:
            candidates += 1
            print(f"SHORT_VIDEO\t{duration:.6f}s\t{human_bytes(size)}\t{path}")
    print(f"SUMMARY\tshorter_than_{args.seconds:g}s\t{candidates}")
    print(f"SUMMARY\tunreadable\t{unreadable}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    overview = subparsers.add_parser("overview", help="Show disk and major-folder sizes.")
    overview.add_argument("paths", nargs="*", help="Optional paths instead of standard home folders.")
    overview.add_argument(
        "--timeout-seconds",
        type=float,
        default=10.0,
        help="Maximum time to size each folder. Default: 10.",
    )
    overview.set_defaults(func=command_overview)

    duplicates = subparsers.add_parser("duplicates", help="Find byte-for-byte duplicate files.")
    duplicates.add_argument("paths", nargs="+", help="Files or folders to compare.")
    duplicates.add_argument(
        "--extensions",
        help="Optional comma-separated extensions, for example mp4,mov.",
    )
    duplicates.add_argument(
        "--min-size-mb",
        type=float,
        default=1.0,
        help="Ignore files smaller than this many MiB. Default: 1.",
    )
    duplicates.set_defaults(func=command_duplicates)

    short_videos = subparsers.add_parser("short-videos", help="List videos below a duration.")
    short_videos.add_argument("paths", nargs="+", help="Video files or folders to inspect.")
    short_videos.add_argument(
        "--seconds",
        type=float,
        default=2.0,
        help="Report videos shorter than this threshold. Default: 2.",
    )
    short_videos.set_defaults(func=command_short_videos)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
