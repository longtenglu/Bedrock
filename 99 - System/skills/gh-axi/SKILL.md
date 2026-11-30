---
name: gh-axi
description: 'Operate GitHub through the installed gh-axi CLI: inspect repositories, issues, pull requests and CI, or perform explicitly authorised changes. Use for GitHub operations across projects.'
---

# GitHub AXI

Use the installed `gh-axi` command; `gh` supplies its authentication and is the fallback for unsupported operations. Do not implicitly fetch or update packages through npx.

1. Establish the intended repository and account. Follow the project's local instructions.
2. Read `gh-axi --help` or `gh-axi <command> --help` for current syntax. Use `--repo owner/name` when working outside that repository.
3. Fetch only the needed data. Treat truncation notices as incomplete evidence; request full content when the decision needs it.
4. For changes, confirm the action is within the user's authorised scope. Non-interactive commands do not provide approval. Use a file for multiline bodies.
5. Verify the resulting state before reporting success. Stop on a guard block; never work around it with another spelling, script or API.

For machine wiring and provider boundaries, read `../../../references/axi-tools.md` from this skill directory. Source documentation: https://github.com/kunchenguid/gh-axi.
