---
name: chrome-devtools-axi
description: 'Control and test web pages using the installed Chrome DevTools AXI CLI. Use for browser interaction, forms, screenshots, console or network inspection; use lighter search/fetch tools for static research.'
---

# Chrome DevTools AXI

Use installed `chrome-devtools-axi`. Honour the current harness's browser-tool requirements and the user's explicit browser choice. Do not implicitly install or update packages through npx.

1. Read `chrome-devtools-axi --help` and the needed subcommand's help. Set `CHROME_DEVTOOLS_AXI_MCP_PATH` to `/opt/homebrew/lib/node_modules/chrome-devtools-mcp/build/src/bin/chrome-devtools-mcp.js`. This uses the installed helper instead of fetching the latest package on startup. If it is missing, repair the installation explicitly before browser use.
2. Use a unique `CHROME_DEVTOOLS_AXI_SESSION` for the task. Use an isolated browser by default, with external-browser attachment variables unset for that invocation. Do not attach to the user's signed-in browser without task-specific authorisation.
3. Inspect current page state before selecting targets. Use fresh element references from the latest snapshot; refresh stale references.
4. Verify state-changing actions with a new snapshot or screenshot. A successful click command is not proof the desired result occurred.
5. Keep personal and TA data within their provider boundaries. Browser writes, uploads and publishing need the user's applicable authorisation; a shell guard does not police browser actions.
6. Stop only the task's own browser session when finished. Do not stop other agents' or the user's browsers.

For machine wiring and the approved local bridge, read `../../../references/axi-tools.md`. Source documentation: https://github.com/kunchenguid/chrome-devtools-axi.
