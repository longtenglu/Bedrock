# Welcome to Your AI OS

This vault combines an **Obsidian Second Brain** (`02 - Knowledge/`) with a **Manager & Worker Task System** (`04 - Tasks/` + `99 - System/`).

## Folder Map

| Folder | What lives here | Private or Reusable? |
|---|---|---|
| `01 - Profile/` | Who you are, weekly priorities, and AI working preferences | Private |
| `02 - Knowledge/` | Obsidian Second Brain: raw notes, interlinked wiki pages, playbooks | Private |
| `03 - Projects/` | Your active coding, writing, or business projects | Private |
| `04 - Tasks/` | Live task board (`Board.md`) and finished reports (`Reports/`) | Private |
| `99 - System/` | Worker engine scripts, model settings, and live runtime logs | Reusable (`runtime/` stays local) |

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
5. **Install external tools only when you need them:**
   - `gh` (for GitHub workflows)
   - `antigravity` (`agy`), `claude`, `codex`, or `pi` (whichever AI coding CLI you prefer).

## Add Your Own Skills (Optional)

This blueprint ships without skills. Skills are personal: write or collect your own, keep them in `99 - System/skills/`, and symlink that folder into whatever agent CLI you use so it is picked up automatically:

```sh
mkdir -p "99 - System/skills"
mkdir -p .claude .agents
ln -s "../99 - System/skills" .claude/skills
ln -s "../99 - System/skills" .agents/skills
```

If you vendor skills you did not write, check their licenses before you publish your vault.
