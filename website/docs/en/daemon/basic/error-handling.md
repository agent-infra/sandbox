# Error Handling

1. Check the HTTP status. Any route can reject a request before returning a result.
2. For a REST JSON response, check `success`, then read the operation result, such as the exit code or file error type.
3. For a successful download or screenshot, read the response bytes directly.
4. For MCP, check the top-level JSON-RPC `error` first. When `tools/call` returns a `result`, inspect `result.isError` and `result.content`.

## Error categories

| Operation | How to read the result |
| :-- | :-- |
| Command | On HTTP 200, check `data.status`. When it is `completed`, a nonzero `data.exit_code` means the command failed |
| Code execution | An exception or timeout returns 200 with `success: false`. Check `data.status` and the error in `data.outputs` |
| Browser | When CDP is unavailable, screenshots and page operations return 503. `/v1/browser/info` can still return 200 with empty metadata |
| Desktop | Denied input returns 403 for a single action. A batch can return 200. Use `data.failed_index` to locate the failed action |
| File download | A 200 or 206 response contains file bytes. On failure, check the status code, including 404, 409, and 416 |

When activating or closing a browser tab by index through the gateway, an out-of-range index can return 200 with `success: false`. Standalone `aiod` returns 404 for an unknown target tab.

A synchronous command can return `running` when its `timeout` expires. For long commands, set `async_mode: true` and check the result later. A code execution timeout resets a native Python or Node.js interpreter session.

### Unknown IDs

| Route | Result |
| :-- | :-- |
| `/v1/shell/view`, `/v1/file/watch/{id}/events` | 404. For file events this happens before the stream opens |
| `DELETE /v1/shell/sessions/{id}` | 200 with `success: false` |
| `/v1/shell/ws` | After the 101 handshake, sends a `terminal_session_not_found` error frame and closes |

## Response format

Most REST JSON responses include `success`, `message`, and `data`. On failure, read `message` and any guidance in `hint`. Single desktop actions also return top-level `status` and `screenshot` fields.

## Validation errors

On 422, read `location`, `message`, and `type` in `errors[]`. For example, a missing `command` in the request body has location `["body", "command"]`.

A missing `path` query parameter has location `["query", "path"]`. A query type error has location `["query"]`. An empty body is validated as `{}`.

## File errors

- Reading a missing file returns 200 with `success: false`. The response has `data.error_type` set to `not_found` and `data.errno_name` set to `ENOENT`.
- `str_replace_editor` returns 400 when the text does not match. With no match, `replace` returns 200 with `success: true` and `data.replaced_count: 0`. A runtime failure returns 200 with `success: false`.

## HTTP status codes

| Status | Common causes |
| :-- | :-- |
| 400 | Invalid operation arguments or a busy terminal |
| 401 | `AIO_API_KEY` is configured and the request lacks a valid key |
| 403 | Rejected `Origin` or desktop input denied by the OS |
| 404 | Missing route, file, session, or watcher |
| 409 | The file changed during a download with `change_policy=abort` |
| 413 | Body too large. Limits are 2 MiB for standard JSON, 64 MiB for file writes, and 8 MiB for MCP, code execution, and PowerShell execution |
| 416 | Invalid download range |
| 422 | Invalid JSON, missing field, wrong type, or unsupported enum value |
| 429 | More than 128 concurrent file watchers |
| 501 | Missing Jupyter backend or an operation unsupported by the embedded kernel |
| 503 | Unavailable interpreter, CDP, or desktop service, or a timeout waiting for file events |

## MCP errors

JSON-RPC errors from `/mcp` include `-32700` (invalid JSON), `-32601` (unknown method), and `-32602` (unknown tool). A failed tool call can return HTTP 200 with `result.isError: true` and details in `result.content`.

## Client handling

Set `BASE_URL` to your sandbox URL. If the Python SDK raises `ValidationError` while parsing a file error, read the JSON over HTTP and inspect `success` and `data.error_type`. The example below reads the file response with `httpx` and uses the SDK for command and code results.

```python
import httpx
from agent_sandbox import Sandbox

client = Sandbox(base_url=BASE_URL)
response = httpx.post(
    f"{BASE_URL}/v1/file/read", json={"file": "/tmp/demo/missing.txt"}
)
response.raise_for_status()
file = response.json()
if not file["success"]:
    print(file["data"]["error_type"], file["data"]["retryable"])  # not_found False

run = client.bash.exec(command="exit 3").data
print(run.status, run.exit_code)  # completed 3

cell = client.code.execute_code(language="python", code="1/0")
if not cell.success:
    print(cell.data.status, cell.data.outputs[0]["ename"])  # error ZeroDivisionError
```

The TypeScript SDK uses `ok` to indicate whether the request succeeded. In the success branch, check `body.success` and the returned data.

```ts
import { SandboxClient } from "@agent-infra/sandbox";

const client = new SandboxClient({ environment: BASE_URL });
const file = await client.file.readFile({ file: "/tmp/demo/missing.txt" });
if (!file.ok) throw new Error("File request failed", { cause: file.error });
const data = file.body.data;
if (!file.body.success && data && "error_type" in data) {
  console.log(data.error_type, data.retryable); // not_found false
}

const run = await client.bash.exec({ command: "exit 3" });
if (!run.ok) throw new Error("Bash request failed", { cause: run.error });
if (run.body.data) {
  console.log(run.body.data.status, run.body.data.exit_code); // completed 3
}

const cell = await client.code.executeCode({ language: "python", code: "1/0" });
if (!cell.ok) throw new Error("Code request failed", { cause: cell.error });
if (!cell.body.success && cell.body.data) {
  console.log(cell.body.data.status, cell.body.data.outputs?.[0]?.["ename"]);
}
```

### Retries

| When to retry | Action |
| :-- | :-- |
| `data.retryable: true` or transient 503 | Retry later. If a dependency is missing, fix the configuration first |
| 429 | Back off between retries |
| 400, 401, 403, 404, 409, 413, 416, 422 | Correct the request, permissions, or resource state before retrying |

## Related documentation

[File Operations](/daemon/basic/file#error-handling) · [Command Execution](/daemon/basic/bash) · [Interactive Terminal](/daemon/basic/shell) · [Authentication](/daemon/basic/authentication)
