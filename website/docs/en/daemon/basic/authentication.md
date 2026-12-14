# Authentication

`aiod` runs without authentication by default, leaving every route open, which suits local use only. For production or non-local access, use `AIO_API_KEY` to verify callers and `AIO_ALLOWED_ORIGINS` to restrict browser origins.

## API key authentication

Set the key at startup with `--api-key` or `AIO_API_KEY`. Prebuilt images also accept `SANDBOX_API_KEY`, which takes precedence when both are set.

```bash
aiod start --api-key my-secret-key
# equivalently
AIO_API_KEY=my-secret-key aiod start
```

Requests can send the key in any of three ways:

```bash
curl "$BASE_URL/v1/sandbox" -H "Authorization: Bearer my-secret-key"
curl "$BASE_URL/v1/sandbox" -H "x-api-key: my-secret-key"
curl "$BASE_URL/v1/sandbox?api_key=my-secret-key"
```

> [!WARNING]
> URL credentials can leak into access logs, browser history, and `Referer`. Use `?api_key=` only when headers are unavailable, such as browser-native WebSockets or VNC pages.

When an API key is configured, protected HTTP requests and WebSocket handshakes require a valid key or return 401. Clients can access these paths without a key:

- `/`, `/health`, `/v1/ping`
- OpenAPI documents: `/openapi.json`, `/v1/openapi.json`, `/v2/openapi.json`

Exemptions match the exact canonical path: subpaths (such as `/health/details`), trailing slashes, encoded separators (`%2f`, `%5c`), and `..` variants all require authentication. Send a valid key for protected endpoints such as `/metrics`.

## Origin policy and request flow

![Origin check, API key and credential isolation](/architecture/aiod-auth-cors.svg)

`aiod` and `computer-use` check the Origin of HTTP requests and WebSocket handshakes before checking the API key. `AIO_ALLOWED_ORIGINS` sets the allowed origins:

- Values: `*`, a comma-separated list (`https://app.example,https://admin.example`), or a JSON array.
- Fallback: when unset, `ORIGINS` is read; when neither is set, all origins are allowed.
- Startup check: an explicit empty value (`""`, `[]`), empty items, or `*` mixed with explicit origins abort startup without falling back to `ORIGINS`.
- Allowed: allowlist matches echo `Origin` with `Vary: Origin`, and valid `OPTIONS` preflights return 204. Requests without an `Origin` header skip the origin check; protected endpoints still require a valid API key when authentication is enabled.
- Rejected: origins that are not allowlisted, empty, or sent in multiple `Origin` headers return 403 (`origin_not_allowed`).

> [!WARNING]
> An Origin policy only guards against cross-origin browser abuse and does not replace the API key. Never expose the unauthenticated Chromium CDP port (default 9222) to untrusted networks.

## Credential isolation and execution identity

When `aiod` and `computer-use` start a child process, they remove `AIO_API_KEY`, `SANDBOX_API_KEY`, and `JWT_PUBLIC_KEY` from its environment. Commands and code do not inherit these variables from the parent process.

`AIO_DEFAULT_USER` affects the account used to run commands and the ownership of files. A `user` field on a request overrides the execution account:

- Unix: running commands or native-interpreter code under another UID requires `aiod` to run as root. The embedded Jupyter kernel ignores `user`.
- Windows: an explicit `user` on a command request returns 400. With `AIO_DEFAULT_USER` set, execution requests return 503.
- Files: reads and writes always use the `aiod` process's own privileges. `sudo` and `AIO_DEFAULT_USER` only set the owner of created or overwritten objects; see [File Operations](/daemon/basic/file#file-ownership).

## Related documentation

- [Error Handling](/daemon/basic/error-handling) — 401, 403, and other status codes
- [Observability](/daemon/basic/observability) — credential redaction in request logs
- [Windows Support](/daemon/basic/windows) — execution limits on Windows
