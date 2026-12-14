# Jupyter

![Jupyter execution](/architecture/aiod-jupyter-kernel.svg)

Use `/v1/jupyter/execute` to run Python cells and read text, plots, or exceptions.

## Requirements

- On Unix, install the embedded kernel with `pip install ipykernel` in the target Python environment before starting `aiod`.
- Windows requires an external Jupyter service. On any platform, a reachable `AIO_JUPYTER_ENDPOINT` takes precedence over the embedded kernel.
- Without a backend, execution returns 501. The session routes can still list and delete native Python sessions created by the [Code Interpreter](/daemon/basic/code).

## Execute code

```bash
curl "$BASE_URL/v1/jupyter/execute" \
  -H "Content-Type: application/json" \
  -d '{"code": "print(6 * 7)"}'
```

> [!IMPORTANT]
> A nonempty `session_id` makes execution stateful by default. Later cells can reuse the session's variables. Set `stateful: false` for a one-off run.

| Request field | Use |
| :-- | :-- |
| `code` | Required. Python code to run |
| `stateful` | Without a `session_id`, cells run once by default. Pass `true` to generate a session ID |
| `kernel_name` | Defaults to the first available kernel. An invalid name returns 422 |
| `cwd` | Sets the embedded kernel's working directory at creation. A missing directory returns 200 with `success: false` and a `DirectoryError` output |
| `timeout` | Execution limit in seconds, from 1 to 900. Defaults to 30 |

## Kernel info

Read `available_kernels` from `GET /v1/jupyter/info` for valid `kernel_name` values. When the embedded kernel is ready, `GET /v1/capabilities` reports `code_interpreter.jupyter_backend: "kernel"`.

## Output formats

The value of `data.status` is `ok`, `error`, or `timeout`. For each item in `data.outputs`, use `output_type` to select the fields to read.

| `output_type` | Fields to read | Source |
| :-- | :-- | :-- |
| `stream` | `name`, `text` | `stdout` and `stderr`, including `print()` output |
| `execute_result` | `data`, `execution_count` | Value of the final expression in a cell |
| `display_data` | `data` by MIME type | `display()` or an inline plot. `image/png` holds a base64-encoded image |
| `error` | `ename`, `evalue`, `traceback` | Exception raised during execution |

Set `BASE_URL` to your sandbox URL. The first cell saves a title. The second reuses it and returns HTML.

```python
from uuid import uuid4
from agent_sandbox import Sandbox

client = Sandbox(base_url=BASE_URL)
sid = uuid4().hex
try:
    client.jupyter.execute_code(session_id=sid, code='title = "Report"')
    result = client.jupyter.execute_code(
        session_id=sid,
        code="from IPython.display import HTML, display\ndisplay(HTML(f'<b>{title}</b>'))",
    ).data
    for out in result.outputs:
        if out.output_type == "display_data" and out.data:
            print(out.data.get("text/html"))
finally:
    client.jupyter.delete_session(sid)
```

## Sessions

The embedded backend reuses a kernel by `kernel_name` and `session_id`. All paths below are relative to `/v1/jupyter`.

| Route | Use |
| :-- | :-- |
| `POST /sessions/create` | Create a session with optional `kernel_name`, `cwd`, and `session_id` |
| `GET /sessions` | List embedded kernel and native Python sessions |
| `GET /sessions/{session_id}` | Read a session. An unknown ID returns 404 |
| `DELETE /sessions/{session_id}` | End matching embedded and native sessions. An unknown ID returns 200 with `success: false` |
| `DELETE /sessions` | End all sessions and return `cleaned_sessions` |
| `POST /sessions/{session_id}/interrupt`, `POST /sessions/{session_id}/restart` | External backend only. The embedded kernel returns 501. To restart it, delete and recreate the session |

### Native backend isolation

When both routes use the embedded kernel, stateful `/v1/code/execute` calls and `/v1/jupyter/execute` can share variables. Prebuilt images default to `AIO_CODE_BACKEND=native`, which keeps variables separate between the routes.

## Timeouts and limits

- On timeout, `aiod` interrupts the cell and waits 2 seconds. If it stops in time, variables survive. Otherwise, it terminates the kernel and releases the session.
- Cell output is capped at 2,000,000 characters. Long streams are truncated. An oversized result or image is replaced with a truncation notice.
- Each active kernel uses memory. The embedded backend defaults to 20 sessions (`AIO_KERNEL_MAX_SESSIONS`) and a 300-second idle timeout (`AIO_KERNEL_SESSION_TIMEOUT_SECS`), which you can tune to limit memory usage. At capacity it evicts the least recently used idle session, or the least recently used session if all are busy.

## Related documentation

[Code Interpreter](/daemon/basic/code) · [Node.js](/daemon/basic/nodejs)
