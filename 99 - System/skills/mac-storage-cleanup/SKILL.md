---
name: mac-storage-cleanup
description: Audit and safely reclaim storage on a Mac by finding large files, abandoned installers, exact duplicates, caches, and disposable media or build artifacts. Use when the user asks why storage is full, what can be removed, or to free MacBook space. Audit read-only first and require explicit confirmation before destructive cleanup.
---

# Mac Storage Cleanup

Reclaim real disk space without deleting unique media, approved masters, active project inputs, or
kept-app data. The audit is read-only. A cleanup begins only after the user has confirmed a concrete
target or category.

Read your backup and media retention rules before cleaning production media,
project builds, or anything whose recovery depends on Git, Time Machine, iCloud, or another machine.

## Safety contract

- Measure first. Record `df` free space before and after, and distinguish logical file size from
  physical space actually recovered.
- Resolve exact paths before deletion. Never use an unresolved glob, a broad home or workspace root,
  or a user-controlled environment variable as a destructive target.
- Treat a general request to audit or free space as permission to inspect, not permission to delete.
  Present the concrete candidates and obtain confirmation. A request that explicitly names the exact
  files or categories and says to remove them is confirmation for those targets only.
- Prefer moving uncertain material to Trash or a dated recovery folder. Explain that storage is not
  reclaimed until Trash is emptied, and obtain separate confirmation before emptying material Trash.
- Never delete a unique original, approved final, current editable source, rebuild script, cut or
  timing map, caption or transcript, credential, Git metadata, or active application data merely
  because it is large.
- Do not remove system files, sealed Apple applications, `/System`, `/Library`, or the user's entire
  `Library`. Inspect specific app-owned subfolders instead.
- Do not remove support data for an application the user chose to keep. Separate the application
  bundle, updater cache, downloads, projects, and user data in the report.
- Keep all scanning local. Do not upload filenames, hashes, documents, or media.

## Audit workflow

1. Establish the baseline with `df -h /System/Volumes/Data`. Note free space and capacity.
2. Map the large categories first: Desktop, Documents, Downloads, Movies, Pictures, Music, Library,
   Applications, and the current workspace. Drill into only the categories that matter.
3. Classify candidates as one of: safe cache, installer, exact duplicate, superseded render or proxy,
   old application, user document or media, active dependency, or unknown.
4. For each proposed removal, report the exact path, logical size, reason, retained canonical copy,
   recovery status, and expected risk.
5. Confirm the destructive list. If the user narrows or protects an item, update the allowlist before
   acting.
6. Delete or stage only the confirmed allowlist. Stop on a path mismatch, missing keeper, failed hash,
   unreadable media file, or unexpected destination collision.
7. Verify every removed target is absent, every promised keeper still exists and opens, and no kept
   app or active project was touched. Re-run the relevant scan and `df`.
8. Report logical bytes removed, physical free-space change, preserved items, and anything excluded.

Use the bundled read-only scanner for repeatable checks:

```bash
python3 scripts/mac_storage_audit.py overview
python3 scripts/mac_storage_audit.py duplicates <path> [<path> ...]
python3 scripts/mac_storage_audit.py short-videos --seconds 2 <path> [<path> ...]
```

The scanner never deletes. Review its candidates against the rules below.

## Exact duplicates

- Same filename or same size is not proof. Require a byte-for-byte SHA-256 match.
- Ignore zero-byte files during hashing. Inspect them separately because they may be invalid files or
  cloud placeholders.
- Choose the keeper deliberately: prefer the established project or footage library, a descriptive
  canonical name, complete metadata, and a path referenced by active scripts.
- Verify the keeper exists and matches immediately before deleting redundant copies.
- APFS clones and hard links may share physical blocks. Deleting a logically large duplicate may
  recover little physical space, so report both measurements.

## Media and production builds

- Duration is metadata, not a junk test. A sub-two-second clip can be an intentional edit segment,
  transition, animation beat, or rebuild dependency.
- Before removing a short clip or generated segment, search manifests, concat lists, scripts, project
  files, and notes for references. Preserve it when a current rebuild depends on it unless the user
  explicitly accepts losing rebuildability.
- Before pruning `build`, `renders`, `frames`, `proxies`, `qc`, or similarly named folders, identify
  the approved final by exact path and validate it with `ffprobe`. Folder names alone do not prove
  disposability.
- Preserve original footage, final delivery files, editable source, approved plates or assets, audio,
  captions, manifests, and the smallest no-loss rebuild path.
- Generated previews, rejected outputs, extracted frames, superseded passes, duplicate masters, and
  abandoned installers are candidates only after the retained final and inputs are verified.
- If production moved to another Mac, verify the current source on that Mac or a separate backup
  before treating the local copy as obsolete.

## iCloud, Trash, snapshots, and apparent space

- Inspect suspicious zero-byte or unavailable files with `ls -lO@` and `mdls`. Do not treat a
  `dataless` file-provider placeholder as empty or corrupt, and do not trigger a large download merely
  to size an iCloud tree.
- Check whether deleted files are still held open with `lsof +L1` when free space does not rise.
- Check APFS and Time Machine snapshots before blaming caches. Snapshot removal is a separate,
  destructive action and needs explicit confirmation.
- A Finder or `du` total may differ from `df` because of APFS clones, purgeable storage, snapshots,
  compression, hard links, or delayed accounting. Do not promise that logical bytes equal reclaimed
  bytes.

## Applications

- Confirm the exact bundle, publisher, and whether the app is kept, unused, or system-protected.
- Report the app bundle separately from its caches, projects, downloads, plug-ins, and support data.
- Quitting an app before removing its cache or updater data is safer. Never delete a current project
  library merely because it sits under `~/Library` or `~/Movies`.
- Apple system applications may be protected by the sealed system volume. Do not disable platform
  protections to remove them for trivial storage savings.

## Completion standard

Done means the confirmed targets are gone, protected files pass their checks, the relevant audit has
no remaining matching candidates, and the final free-space figure is measured rather than estimated.

