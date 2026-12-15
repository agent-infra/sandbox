# Diagram sources

The figures under `docs/public/architecture/` are drawn by hand on a 10 px grid with the arch-atlas kit. Each one is
written twice as a self-contained SVG, `<name>.svg` (light) and `<name>.dark.svg` (dark): the same drawing with one
theme's colour variables baked in, a rounded panel, system fonts, no external references. The English and Chinese
pages share them, so every label is English.

```bash
cd website-public/diagrams
python3 render.py                          # every figure -> ../docs/public/architecture/<name>.svg + <name>.dark.svg
python3 render.py --only aiod-overview     # one or more names, comma-separated
python3 render.py --preview /tmp/figs      # also the HTML pages with the 40 px layout grid
python3 render.py --qa /tmp/figs-qa        # also screenshots at docs width: light on white, dark on #121212
```

Pages keep the plain `![alt](/architecture/<name>.svg)`. `theme/index.tsx` renders both files for any
`/architecture/*.svg` image and `theme/arch-diagram.css` shows the one that matches `html.dark`, so a new figure must
come through `render.py` or its dark file will be missing.

Python 3 only. `--qa` drives Google Chrome headless; set `CHROME` to use another binary. Keep previews and
screenshots outside the repo.

| File | What it holds |
| --- | --- |
| `archkit.py` | The arch-atlas kit, plus `standalone()` (the SVG an `<img>` can load) and `qa_shots()` |
| `figs_common.py` | Set-wide rules (canvas, colours, words) and the sequence helpers; read its docstring first |
| `figs_*.py` | One module per area; each exports `FIGURES = [(name, fn)]` |
| `figs_ui.py` | Shared parts for the illustrated figures: windows, files, pills, cards, a chart and single-stroke icons |
| `figs_examples.py` | The examples-page scenes: windows, a table, a chart and file cards instead of lanes |
| `GLOSSARY.md` | The names figures use, and the words that never appear in one |
| `aiod-boot-to-ready.html`, `aiod-computer-use.html` | Older hand-drawn figures that no page references; `render.py` leaves them alone |

## Conventions

- 800 px wide, so a figure shows near 1:1 in the docs column; height fits the content; content centred.
- Colour means the same thing everywhere: amber = a caller, green = the aio daemon and what it does itself, violet = a
  separate process it talks to, gray = parts a prebuilt image adds, neutral = the user's own things.
- Colours come only from the theme variables in `archkit.CSS` (the light `:root` table and the dark table); never write
  a colour literal in a figure, or it will not follow the dark theme. Shadows use `--shadow`, text on an accent `--onaccent`.
- Lines: green = request, blue = start or control (blue is also the person's path in the human-in-the-loop figure),
  violet dashed = events and streams, gray = replies, gray dashed = optional or image only, red = refused or gone.
- Routes, ports, fields and frame types are mono. A box has a title and at most one short sub-line.

## Reading guide

**aiod-existing-environment** — Daemon › Introduction (the hero)
- The environment is a stack of three cards, container in front and VM and desktop behind, each with a small tab: the
  daemon goes into whichever one you already have.
- The aio daemon is the anchor: a green card with a soft halo and a `one binary` pill, reached from the Agent
  (`SDK · MCP client`) over HTTP, WebSocket and MCP.
- The user's own things stay in place: toolchain (`bash` `python` `node`), projects, apps (`browser` `GUI` `services`),
  all on your image's OS and dependencies. Icons are drawn as single-stroke paths in the theme colours.

**aiod-overview** — Daemon › Architecture
- One process serves `/v1/*`, `/v2/computer/*` and `/mcp`; standalone it listens on `:18091` (`crates/aio-daemon/src/config.rs`).
- Code (commands, files, terminal, interpreters) runs in the daemon itself. Browser and Desktop are separate processes:
  Chromium over CDP, the computer-use worker on `:18100` (`crates/aio-core/src/config.rs`).
- In the prebuilt Linux image, nginx `:8080` sits in front and the daemon runs on `:8091` (`SANDBOX_SRV_PORT`).

**aiod-capabilities** — Daemon › Architecture › Dependencies and capabilities
- `GET /v1/capabilities` probes each dependency; the tree groups them as Code, Browser and Desktop with the routes each enables.
- The example host has no desktop worker: `/v2/computer/*` answers 503 while everything else keeps working.

**aiod-permission-model** — Daemon › Architecture › Permissions and access
- The origin check (`AIO_ALLOWED_ORIGINS`, 403) runs before the key check (`AIO_API_KEY`, 401): `aio-core/src/middleware/origin.rs`.
- Commands, PTY and code run as the request `user`, by default `AIO_DEFAULT_USER` (`runtime/exec_policy.rs`).
- File requests use the daemon's own access; `user` and `sudo: true` only choose the owner of new files. Windows
  answers an explicit `user` with 400.

**aiod-auth-cors** — Daemon › Authentication (to be embedded by the docs owner)
- One lane per kind of request. The Origin gate runs first (`aio-core/src/middleware/origin.rs`): an allowed preflight
  is answered there with 204, another Origin gets 403; requests without an `Origin` header pass it.
- The API key gate (`AIO_API_KEY`) has an open slot for the exact public routes (`/`, `/health`, `/v1/ping`, the
  OpenAPI documents); any other route without a valid key gets 401. With no key set the gate is open.
- Child processes start without `AIO_API_KEY`, `SANDBOX_API_KEY` and `JWT_PUBLIC_KEY`
  (`STRIPPED_CHILD_ENV_KEYS` in `aio-core/src/runtime/process_env.rs`, which also drops `BASH_ENV`, `ENV`,
  `PROMPT_COMMAND`).

**aiod-browser-cdp** — Daemon › Browser API (top)
- Four lanes into one Chromium window (tabs, address bar, page). Standalone: REST through the daemon (screenshot, tabs,
  cookies), or a CDP client attaches to the `cdp_url` that `/v1/browser/info` returns.
- Prebuilt image only (gray dashed): nginx `:8080` sends `/v1/browser/page/*`, tabs, cookies and network to the browser
  service ("browser-tools", `127.0.0.1:18200`), and `/cdp/*` through the CDP gateway (`127.0.0.1:19222`).

**aiod-browser-use-flow** — Daemon › Examples › Browser Use (scene)
- ① writes `index.html` and `thanks.html` to `/tmp/webapp`, ② starts `python3 -m http.server 18780`, whose log shows the
  page request. The agent takes `cdp_url` from `/v1/browser/info`, and ③ Playwright drives the page over CDP.
- The page is the example's own: "Greeter", `Ada` filled in, "Greet" clicked, `hello, Ada`, the "Thanks" link.
  `page.screenshot()` saves `greeter.jpg` on the agent's side.

**aiod-code-backends** — Daemon › Code › How it picks a backend
- Python takes the first tier that applies: Jupyter server (`AIO_JUPYTER_ENDPOINT`), embedded `ipykernel`, native REPL.
  JavaScript always runs on the native REPL. The names under the boxes are the `backend` values.
- `AIO_CODE_BACKEND=native|kernel` pins one tier instead.

**aiod-jupyter-kernel** — Daemon › Jupyter (top)
- The daemon is the kernel client: it runs cells in an embedded `ipykernel` over ZMQ, unless a reachable
  `AIO_JUPYTER_ENDPOINT` server is configured, which is preferred.
- The notebook shows the page's example: `title = "Report"`, then `display(HTML(...))` returning `display_data`
  (`text/html`); outputs are `stream`, `execute_result` or `display_data`. A session keeps variables between cells.
- `AIO_CODE_BACKEND=native` (the prebuilt images' default) keeps `/v1/code` in the native REPL, apart from Jupyter.

**aiod-jupyter-footprint** — Daemon › Jupyter › Memory usage
- Data: `research/2026-08-aiod-code-exec/aiod-vs-v1-benchmark.md` (0.5 CPU, 0.5 GiB, one warm kernel each).
- The totals are container memory; the bars are per-process RSS, which counts shared pages in each process, so they add
  up to more than the total.

**aiod-code-execution-flow** — Daemon › Examples › Code Execution (scene)
- ① writes the example's `sales.csv` (month, revenue, cost; 2026-01 to 2026-06). ② runs two cells in the `analysis`
  kernel: the first prints `df.margin.describe()` as a `stream` output (count 6, mean 57.5, std 13.546217), the second
  draws revenue and cost as grouped bars and `savefig()`s `/tmp/analysis/plot.png`.
- ③ downloads the PNG to the agent as `margin.png`; ④ deletes the session.

**aiod-computer-action** — Daemon › Desktop automation (top)
- The daemon proxies `/v2/computer/*` to the computer-use worker (`:18100`), the only process that touches the desktop.
- The worker's route families with icons; `actions` takes 29 action types (`DisplayAction` in
  `aio-core/src/models/display.rs`). The screen shows a click on a button whose accessibility node is outlined; the strip
  below is a recording.

**aiod-human-in-loop** — Daemon › Desktop automation › Human in the loop
- The agent's tool calls and a person's viewers reach the same PTY session, Chromium and desktop, both through `:8080`.
- Viewer paths from the image's nginx: `/terminal`, `/browser-ui`, `/vnc/` (WebShell, DevTools, noVNC).

**aiod-mcp-flow** — Daemon › Examples › MCP (scene)
- An MCP host speaks JSON-RPC to `POST /mcp`: `initialize`, `tools/list`, `tools/call` (`api/mcp.rs` also answers `ping`).
- The four built-in tools the example uses or mentions, by monogram: files, commands, code, browser. The full list also
  has `sandbox_str_replace_editor`, `sandbox_get_context`, `sandbox_get_packages`, `sandbox_load_skill` and the two
  desktop tools; Windows lists `sandbox_execute_powershell` in place of `sandbox_execute_bash`.
- Every call answers with `content` and `isError` (the example's step-1 result).

**aiod-terminal-flow** — Daemon › Examples › Interactive Terminal (scene)
- The transcript of session `demo-1`, with each line placed opposite the call that produced it: `cd /tmp && export
  GREETING=hello` and `pwd && echo $GREETING` over REST, then the `read -p "name: "` prompt answered by `write Ada`,
  then `uname -s` over the WebSocket. The `/tmp $` prompts show the state carrying over.
- A reattach replays the buffer as `restore_output`, then `terminal_restored` (details in aiod-terminal-reconnect).

**aiod-terminal-reconnect** — Daemon › Examples › Interactive Terminal › Reconnect
- While the daemon runs, a dropped socket leaves the command running; its output is buffered.
- Reattaching with the same `session_id` gets `ready`, `restore_output`, `terminal_restored`, then live output; the
  command's exit sends `process_exit` (`api/shell_ws.rs`).
- After a daemon restart the old id answers `terminal_session_not_found` (`services/shell/mod.rs`): create a new session.

**aiod-watch-flow** — Daemon › Files › Watch, and Examples › File Operations
- Create a watcher, let a command write, long-poll with the returned `cursor`, stop it with `DELETE`.

**aiod-agent-task** — Daemon › Examples › Agent Calls the Sandbox (scene)
- Four calls on one filesystem with the example's data: `agent-data.txt` holds 3, 7, 12, 5; `wc -l` prints 4 with exit 0;
  Python sums the lines into `agent-result.txt` and prints `sum written`; the read returns 27.
- The Python card abbreviates the file paths with `…`; the arrows show which files it reads and writes.

**aiod-bash-exec** — Daemon › Command Execution (top; commands from the page)
- Each `/v1/bash/exec` call starts a new process; `session_id` only groups calls (cwd, user, output history), and
  `cd` / `export` do not carry over (the crossed line).
- Sync returns `stdout`, `stderr`, `exit_code`; `async_mode: true` returns a `command_id` for `output` (offset, `wait`),
  `write` and `kill`. On Linux a command's child processes are cleaned up when it ends.

**aiod-shell-pty** — Daemon › Interactive Terminal (top)
- One long-lived PTY keeps the directory, variables and running programs (the window shows `cd`, `export`, a REPL).
- REST (`exec`, `write`, `view`, `kill`) and the WebSocket (`input`, `output`, `resize` frames) reach the same session;
  a reattach replays the scrollback as `restore_output` (`api/shell_ws.rs`).

**aiod-file-ops** — Daemon › File Operations (top)
- Four groups of `/v1/file/*` routes act on one filesystem; watch events come back as poll results or SSE.
- Commands, terminals, code and browser downloads use the same filesystem.

**aiod-nodejs-exec** — Daemon › Node.js (top)
- The page's `globalThis.count` example. Without `stateful: true` every call gets a fresh REPL, so the second call's
  `count += 1` starts from `undefined` and gives `NaN`.
- `stateful: true` with a `session_id` sends both calls to one REPL that keeps its globals: `count` is 2.

**aiod-cdp-connect** — Daemon › CDP Access (top)
- ① `/v1/browser/info` returns `cdp_url`: the daemon reads Chromium's `/json/version` and rewrites the address with
  `X-Forwarded-*` (`api/browser.rs`).
- ② The client opens a WebSocket to `/cdp/devtools/*` through a proxy: nginx `:8080` in the images, your own reverse
  proxy for a standalone daemon.

**aio-sandbox-overview** — Guide › Introduction
- One container behind nginx `:8080`: agent tools (the aio daemon, Chromium) and human surfaces (VNC, code-server,
  the preview proxy), all on one filesystem.

**aio-agent-calls-sandbox**, **aio-agent-in-sandbox** — Guide › Agent Call Sandbox vs In Sandbox
- The same container in the same place in both. Outside, the agent calls port 8080 and can drive several sandboxes
  (the stacked frames); inside, the agent process calls `127.0.0.1:8080` and shares the filesystem.

## Left out on purpose

- The `SIGWINCH` redraw on reattach; `/v1/shell/{write,view,kill,wait}` (the terminal page lists them).
- Windows in the browser and terminal figures (the pages' tables cover it).
- The probe and clean-up steps of the browser example, and `/v1/file/list` in the code example.
- In the image, cdp-proxy (`:9222`) in front of the CDP gateway; the gateway box stands for both.
