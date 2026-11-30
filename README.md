# Bedrock

A clean starter blueprint for a personal AI operating system. One Obsidian vault that is also an agent readable knowledge base and a manager plus worker task system. Plain Markdown, YAML frontmatter, no database, no build step, no vendor lock in.

It is the starting point, not someone's life: every personal folder ships as an empty stub, so you are not inheriting anybody's notes, and nothing you fill in has to leave your machine.

## Why this shape

* **It outlives the model.** Everything is Markdown on disk. Swap Claude Code, Codex, Gemini CLI, Pi, or Cursor and the vault still works, because the rules live in `AGENTS.md` instead of in a vendor's memory store.
* **One manager, many workers.** A manager agent owns the vault, the task board, and your priorities. Coding work gets an isolated git worktree and its own branch, so an agent never dirties the checkout you are working in.
* **Private by default.** `.env` files, keys, `Private/` folders, and live runtime state are gitignored from the first commit. The knowledge base is yours; only the structure is published.

## Layout

| Folder | What lives here | Private or reusable |
|---|---|---|
| `01 - Profile/` | Who you are, weekly priorities, working preferences | Private |
| `02 - Knowledge/` | Second Brain: raw sources, interlinked wiki pages, catalogs, playbooks | Private |
| `03 - Projects/` | Active projects, one subfolder each, plus `Archive/` | Private |
| `04 - Tasks/` | Task board and finished reports | Private |
| `99 - System/` | Task engine scripts, model routing, gitignored runtime state | Reusable |
| `AGENTS.md` / `CLAUDE.md` | The manager ruleset your agent loads at session start | Reusable |
| `START HERE.md` | First boot walkthrough for a human | Reusable |

## First boot

1. **Clone or template it.**
   ```sh
   gh repo create my-os --template longtenglu/Bedrock --clone --private
   ```
   Or `git clone https://github.com/longtenglu/Bedrock my-os`.
2. **Open the root folder as an Obsidian vault.** `.obsidian/` arrives with graph, backlinks, and clean defaults already configured.
3. **Fill in `01 - Profile/`.** `About Me.md`, `Focus Now.md`, and `Preferences.md` are the only files you must edit before the agents behave like they know you.
4. **Smoke test both engines.**
   ```sh
   python3 "02 - Knowledge/okf-cli.py" index
   bash "99 - System/engine/session-check.sh"
   ```
5. **Point your agent CLI at the vault** and let it read `AGENTS.md`. It runs the session check, picks up the one task already sitting in `To Do`, and gets out of the way.

## The two engines

**Second Brain (`02 - Knowledge/`).** Three layers: `raw/` holds immutable sources, `wiki/` holds AI maintained pages that link to each other, and `Index.md` plus `catalog/*.md` plus a chronological `Log.md` make the whole thing navigable. Pages follow Open Knowledge Format conventions, so external bundles can be mounted read only under `mounts/`.

`okf-cli.py` is a dependency free navigator for agents that do not want to re read the vault:

```sh
python3 "02 - Knowledge/okf-cli.py" index wiki      # what exists
python3 "02 - Knowledge/okf-cli.py" find "context engineering"
python3 "02 - Knowledge/okf-cli.py" read wiki/concepts/context-engineering
```

**Task system (`04 - Tasks/` plus `99 - System/engine/`).** `Board.md` is the interface: `Waiting on Me`, `In Progress`, `To Do`, `Done`. Helper scripts keep it cheap to touch.

```sh
bash "99 - System/engine/task.sh" list
bash "99 - System/engine/task.sh" add "Draft the Q1 outline"
bash "99 - System/engine/spawn-worker.sh" T-001 "03 - Projects/my-app" "Add retry logic" --harness pi
```

`99 - System/settings/models.json` is where you decide which harness and model handles heavy work versus quick edits.

## What is deliberately not included

**Skills.** They are personal, and they are usually third party code you should check before republishing. Add your own under `99 - System/skills/` and symlink that folder into whichever agent CLI you use. `START HERE.md` has the exact commands.

**Your data.** Profile, Knowledge, Projects, and Tasks are stubs on purpose.

## Requirements

Obsidian (optional but nice), Python 3.10 or newer, Bash, and git. Any agent CLI works: the rules are Markdown, not tool specific config.

## License

Apache License 2.0. See [LICENSE](LICENSE). Pages use Open Knowledge Format conventions, described in [Google Cloud's knowledge catalog tools](https://github.com/GoogleCloudPlatform/knowledge-catalog), also Apache 2.0.
