# Welcome to Your AI OS

This vault combines an **Obsidian Second Brain** (`02 - Knowledge/`) with a **Manager & Worker Task System** (`04 - Tasks/` + `99 - System/`).

## Folder Map

| Folder | What lives here | Private or Reusable? |
|---|---|---|
| `01 - Profile/` | Who you are, weekly priorities, and AI working preferences | Private |
| `02 - Knowledge/` | Obsidian Second Brain: raw notes, interlinked wiki pages, playbooks | Private |
| `03 - Projects/` | Your active coding, writing, or business projects | Private |
| `04 - Tasks/` | Live task board (`Board.md`) and finished reports (`Reports/`) | Private |
| `99 - System/` | Shared skills, worker engine scripts, model settings, and live runtime logs | Reusable (`runtime/` stays local) |

## 5-Minute First-Boot Setup

1. **Open as an Obsidian Vault:** Open this root folder in Obsidian (`.obsidian/` is pre-configured with graph, backlinks, and clean defaults).
2. **Fill in your profile:** Edit `01 - Profile/About Me.md`, `01 - Profile/Focus Now.md`, and `01 - Profile/Preferences.md`.
3. **Initialize Git (optional for version history):**
   ```sh
   git init -b main
   git add -A
   git commit -m "chore: initial AI OS"
   ```
4. **Smoke-test the Second Brain & Task Engine:**
   ```sh
   python3 "02 - Knowledge/okf-cli.py" index
   bash "99 - System/engine/session-check.sh"
   ```
5. **Install external tools only when you need those skills:**
   - `ffmpeg` and `yt-dlp` (for `watch`, `youtube-transcript`, `video-effects`)
   - `gh` / `gh-axi` (for GitHub workflows)
   - `playwright` (for `webapp-testing`)
   - `antigravity` (`agy`), `claude`, `codex`, or `pi` (whichever AI coding CLI you prefer — hidden `.agents/` and `.claude/` symlinks expose all skills in `99 - System/skills/` automatically).
