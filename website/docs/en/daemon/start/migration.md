# Migration Guide

This guide covers key changes when upgrading from the Python AIO Sandbox 1.x server to the `aiod`-backed runtime.

## Deployment

- **Keep using container images**: update your image to a prebuilt image listed on [Releases](/daemon/start/releases) and keep connecting through gateway port 8080.
- **Add to an existing environment**: install the standalone `aiod` binary directly in an existing container, VM, or host (port 18091 by default); see [Quick Start](/daemon/start/quick-start).

## Auth and CORS

1.x ticket and JWT verification have been removed. Deployments that only set `JWT_PUBLIC_KEY` should switch to `AIO_API_KEY` (prebuilt images also accept `SANDBOX_API_KEY`) and pass `Authorization: Bearer <key>` or `x-api-key: <key>`.

HTTP and WebSocket share one Origin check:

- Set `AIO_ALLOWED_ORIGINS` to restrict browser origins (takes precedence over `ORIGINS`).
- Leaving both unset allows all origins.
- Setting an empty string or empty array prevents startup.

## API changes

### Commands and terminals

- Linux commands use `POST /v1/bash/exec`. Each call runs a separate temporary process, so `cd` and `export` apply only to that call; reusing `session_id` keeps the session's `exec_dir`, and per-call variables go in `env`.
- Interactive terminals use `/v1/shell/*` and WebSocket `/v1/shell/ws` over native PTYs; recreate sessions after a daemon restart.
- Windows commands use `POST /v1/powershell/exec`, `POST /v1/powershell/output`, and `POST /v1/powershell/kill` with PowerShell 7 (`pwsh.exe`).

### Files

- `/v1/file/*` routes can return HTTP 200 with `success: false` on runtime filesystem errors; check both HTTP status and `success`.
- File-watch SSE events live at `/v1/file/watch/{watcher_id}/events`, and single-shot polling uses `POST /v1/file/watch/{watcher_id}/poll`; see [File Operations](/daemon/basic/file).

<a id="code"></a>

### Code execution

- `/v1/code/execute` and `/v1/nodejs/execute` default to stateless execution (`stateful: false`). Pass `"stateful": true` on each call and reuse `session_id` to preserve variables.
- `/v1/jupyter/execute` remains stateful whenever a nonempty `session_id` is passed. With `AIO_CODE_BACKEND=native`, `/v1/code/execute` and `/v1/jupyter/execute` keep separate Python state even with the same `session_id`.

<a id="browser"></a>

### Browser

Full browser capabilities (Chromium, CDP gateway, and page tools) are provided by the prebuilt images; see the [Browser guide](/guide/basic/browser) and [Browser API](/daemon/basic/browser). In standalone deployments, connect directly to the environment's CDP endpoint. `/v1/browser/actions` requires `computer-use`.

<a id="desktop"></a>

### Desktop automation

Desktop automation uses `/v2/computer/*`, served by the separate `computer-use` worker with screenshots, 29 actions, accessibility queries, app management, and recordings; see [Desktop Automation](/daemon/basic/display). Setting `AIO_COMPUTER_USE_URL=""` disables desktop proxying and returns 503.

<a id="mcp"></a>

### MCP

Tool discovery and calls use `POST /mcp`, replacing the old `/v1/mcp/*` management routes. `EXTRA_MCP_SERVERS` registers stateless Streamable HTTP upstreams on loopback addresses. After upgrading, verify tools with `tools/list` and check `isError` in `tools/call` responses.

## 1.x SDK compatibility

Most `/v1/*` routes called by older SDKs continue to work. Check these differences against the [API reference](/daemon/api) before upgrading:

- **Removed routes**: Node.js session PATCH routes, skill CRUD, sandbox shutdown hooks, and runtime proxy mapping are no longer served; use `PROXY_MAP` for static container mappings.
- **Execution user and file ownership**: on Linux, `AIO_DEFAULT_USER` sets the default execution account. File reads and writes use the permissions of the `aiod` process; a root daemon applies the configured default owner on create or atomic replace, and `/v1/file/write` accepts `sudo: true` for root ownership.

After upgrading, check `/health` and `/v1/capabilities`, then verify command execution, file read/write, and stateful code execution. See [Deployment Guide](/daemon/ops/deployment).
