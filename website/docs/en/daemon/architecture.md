# Architecture

![How aiod connects clients to local tools](/architecture/aiod-overview.svg)

`aiod` runs inside the target environment that an agent operates on, exposing tools over HTTP, WebSocket, and MCP. The host platform manages container or VM lifecycle, resource limits, and tenant isolation.

## Deployment models

- **Standalone binary**: install `aiod` directly into an existing container, VM, or host. Clients connect directly to its HTTP, WebSocket, and MCP interface and reuse the existing toolchain and filesystem.
- **[Prebuilt Linux images](/daemon/start/quick-start#prebuilt-images)**: a gateway provides a unified entrypoint, forwarding core tool requests to `aiod` while bundling the browser gateway, viewers, and optional desktop environment.

The [API reference](/daemon/api) covers `/v1/*`, desktop automation under `/v2/computer/*`, and `POST /mcp`. Fetch the platform-specific OpenAPI schema at `/v1/openapi.json`, or run `aiod print-openapi` on a standalone installation. See [Quick Start](/daemon/start/quick-start) and [Deployment Guide](/daemon/ops/deployment) for default addresses, ports, and startup options.

## Capabilities and dependencies

`aiod` provides files, commands, terminals, code execution, and MCP tools out of the box. Browser and desktop capabilities are optional backends; omitting either leaves core tools unaffected.

![Runtime dependencies and their APIs](/architecture/aiod-capabilities.svg)

| Tier | Capability and dependency | Main routes |
| --- | --- | --- |
| Core tools | Files (local filesystem) | `/v1/file/*` |
| Core tools | Commands and terminals (Linux `bash`/`sh`, writable `/tmp` and child-process reaping; Windows PowerShell 7 `pwsh.exe`) | `/v1/bash/*`, `/v1/powershell/*`, `/v1/shell/*` |
| Core tools | Code execution (Python, Node.js, optional Jupyter) | `/v1/code/*`, `/v1/nodejs/*`, `/v1/jupyter/*` |
| Core tools | MCP tool server (built-in tools and optional local stateless HTTP upstreams) | `POST /mcp` |
| Image capabilities | Browser Use (prebuilt images bundle Chromium and gateway for CDP and page automation) | `/v1/browser/*`, `/cdp/*` |
| Image capabilities | Computer Use (`computer-use` running inside an interactive desktop session) | `/v2/computer/*`, `/v1/browser/actions`, `/v1/display/record` |

> [!NOTE]
> On [Windows](/daemon/basic/windows), `aiod.exe` can run as a service in Session 0 while `computer-use.exe` runs inside the signed-in user's desktop session. Leaving `AIO_COMPUTER_USE_URL` empty or setting it to `off` disables desktop proxying.

## Sessions and state

- **Commands**: each `/v1/bash/exec` call runs a separate temporary process. Use `/v1/shell/*` interactive terminals to keep working directory and environment variables across commands.
- **Code execution**: `/v1/code/execute` and `/v1/nodejs/execute` are stateless by default. Pass `stateful: true` on each call and reuse `session_id` to keep variables. With `AIO_CODE_BACKEND=native`, `/v1/code/execute` and `/v1/jupyter/execute` maintain separate Python state even with the same `session_id`.
- **Restarts**: terminal sessions, code sessions, file watchers, and editor undo history reset when the daemon restarts. Persist important outputs to storage.

## Permissions and security

![Daemon account and request user](/architecture/aiod-permission-model.svg)

- **Execution account**: on Linux, `AIO_DEFAULT_USER` sets the default account. Commands and native interpreters accept `user` per request, the embedded Python kernel uses the default account, and Windows does not support per-request user switching.
- **File permissions**: file reads and writes use the permissions of the `aiod` process. On Linux, a root daemon applies the configured default owner on create or atomic replace, and `/v1/file/write` accepts `sudo: true` to assign root ownership.
- **Access control**: configure `AIO_API_KEY` for client authentication and `AIO_ALLOWED_ORIGINS` for browser origin checks. Keep daemon and CDP endpoints on a trusted network; see [Deployment Guide](/daemon/ops/deployment).

## Readiness

- Before startup: run `aiod doctor --json` for an offline host check with no side effects.
- Liveness: call `GET /health`.
- Capability check: call `GET /v1/capabilities` (see [Sandbox Information](/daemon/basic/sandbox)) before dispatching tasks to confirm required tools are ready.
