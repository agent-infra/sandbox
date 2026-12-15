# Glossary

Figure labels use the left column. The figures serve the English and the Chinese docs, so labels stay in English.
Add a row whenever a name gets corrected.

| Use | Not | Notes |
|---|---|---|
| aio daemon | aiod, AIOD, the daemon, server | Label for the daemon in figures. File and binary names keep `aiod`. |
| computer-use worker | CU worker, cua, desktop agent | Binary `computer-use`, `127.0.0.1:18100`. Serves `/v2/computer/*`. |
| Agent | bot, LLM, AI | The caller. Amber. |
| SDK | client library | Python / TypeScript SDKs over the v1 API. |
| MCP client | MCP host | Calls `POST /mcp`. |
| Playwright / Puppeteer | CDP client (alone) | What connects to `cdp_url`. |
| Chromium | Chrome, browser kernel | The browser in the images. |
| cdp-gateway | CDP GW, gateway (alone) | Image component, `127.0.0.1:19222`; launches Chromium (after readiness by default, on first use with `BROWSER_START_MODE=lazy`). |
| cdp-proxy | — | Image component on `:9222`, rewrites discovery to the public address. |
| browser-tools | BT | Linux image service, `127.0.0.1:18200`. Behind nginx: `/v1/browser/{page,tabs,cookies,state,network,captcha}`. |
| nginx `:8080` | front door, ingress | The Linux image's single entry. The Windows image's entry is Caddy `:8080`. |
| AIO Sandbox image | all-in-one image, AIO image | The 2.1.4 container images. |
| PTY session | tmux session, durable session | `/v1/shell/*`, native PTY only. |
| native REPL | harness, sidecar REPL | The `native` code tier. |
| embedded kernel | Jupyter sidecar | The `kernel` tier (IPython, Linux). |
| Jupyter server | external interpreter, code-interpreter endpoint | The `endpoint` tier: `AIO_JUPYTER_ENDPOINT`. |
| PowerShell 7 (`pwsh`) | PowerShell (alone), Windows PowerShell 5.1 as the engine | Windows command engine. 5.1 is never used to run commands. |
| `session_id` | session key | Mono. |
| `stateful: true` | persistent, keep-alive | Mono. Code and Node.js are stateless without it. |
| `AIO_API_KEY` | token, API token | Mono. |
| `AIO_DEFAULT_USER` | default account | Mono. Default account for processes and owner of new files. |
| `sudo` | — | Mono. A file-ownership switch (`sudo: true` → owned by root), not a process privilege. |

## Never in a figure

Non-desktop `/v2/*` routes (only `/v2/computer/*` remains), durable, tmux, relay, `AIO_API_SURFACE`, `--api-surface`,
and the removed browser routes `/v1/browser/{navigate,snapshot,evaluate,click,fill,upload,cdp}`.
