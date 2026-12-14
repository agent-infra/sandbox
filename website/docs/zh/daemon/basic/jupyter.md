# Jupyter

![Jupyter 代码执行流程](/architecture/aiod-jupyter-kernel.svg)

使用 `/v1/jupyter/execute` 运行 Python 代码单元，读取文本、图表或异常信息。

## 运行要求

- Unix 主机可使用内嵌内核。启动 `aiod` 前，在目标 Python 环境运行 `pip install ipykernel`。
- Windows 需要外部 Jupyter 服务。任何平台上，可达的 `AIO_JUPYTER_ENDPOINT` 都优先于内嵌内核。
- 没有可用后端时，执行接口返回 501。仍可通过会话接口列出和删除 [代码解释器](/zh/daemon/basic/code) 创建的原生 Python 会话。

## 执行代码

```bash
curl "$BASE_URL/v1/jupyter/execute" \
  -H "Content-Type: application/json" \
  -d '{"code": "print(6 * 7)"}'
```

> [!IMPORTANT]
> 传入非空 `session_id` 时默认保留变量，后续请求可复用同一会话。要改为一次性执行，显式传 `stateful: false`。

| 请求字段 | 用法 |
| :-- | :-- |
| `code` | 必填，待执行的 Python 代码 |
| `stateful` | 没有 `session_id` 时默认一次性执行。传 `true` 可让服务生成会话 ID |
| `kernel_name` | 默认取首个可用内核。名称无效返回 422 |
| `cwd` | 内嵌内核在创建时设置工作目录。目录不存在时返回 200、`success: false` 和 `DirectoryError` 输出 |
| `timeout` | 执行时限为 1–900 秒，默认 30 秒 |

## 内核信息

`GET /v1/jupyter/info` 的 `available_kernels` 列出可用于 `kernel_name` 的名称。内嵌内核就绪时，`GET /v1/capabilities` 返回 `code_interpreter.jupyter_backend: "kernel"`。

## 输出格式

`data.status` 为 `ok`、`error` 或 `timeout`。遍历 `data.outputs`，按 `output_type` 读取对应字段。

| `output_type` | 读取字段 | 来源 |
| :-- | :-- | :-- |
| `stream` | `name`、`text` | `stdout` 和 `stderr`，例如 `print()` 的输出 |
| `execute_result` | `data`、`execution_count` | 单元最后一个表达式的值 |
| `display_data` | 按 MIME 类型读取 `data` | `display()` 或内联图表。`image/png` 是 Base64 编码的图片 |
| `error` | `ename`、`evalue`、`traceback` | 执行时抛出的异常 |

将 `BASE_URL` 设为沙箱地址。第一个单元保存标题，第二个单元复用标题并返回 HTML。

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

## 会话管理

内嵌内核按 `kernel_name` 和 `session_id` 复用。下表路径均相对于 `/v1/jupyter`。

| 路由 | 用途 |
| :-- | :-- |
| `POST /sessions/create` | 提前创建会话，可指定 `kernel_name`、`cwd` 和 `session_id` |
| `GET /sessions` | 列出内嵌内核和原生 Python 会话 |
| `GET /sessions/{session_id}` | 查看会话。未知 ID 返回 404 |
| `DELETE /sessions/{session_id}` | 删除匹配的内嵌和原生会话。未知 ID 返回 200 和 `success: false` |
| `DELETE /sessions` | 结束全部会话，返回 `cleaned_sessions` |
| `POST /sessions/{session_id}/interrupt`、`POST /sessions/{session_id}/restart` | 仅外部后端支持。内嵌内核返回 501，需重启时可删除后重建 |

### 原生后端隔离

两个执行接口都使用内嵌内核时，`/v1/code/execute` 的有状态调用和 `/v1/jupyter/execute` 可共享变量。预构建镜像默认使用 `AIO_CODE_BACKEND=native`，此时两个接口分别保存变量。

## 超时与限制

- 内嵌内核超时后，`aiod` 中断当前单元并等待 2 秒。单元及时停止则保留变量，否则终止内核并回收会话。
- 单元输出上限为 2,000,000 字符。超长的流式输出会截断，单条超限的结果或图片会替换为截断提示。
- 每个活动内核都会占用内存。内嵌内核默认最多保留 20 个会话（`AIO_KERNEL_MAX_SESSIONS`），空闲 300 秒后回收（`AIO_KERNEL_SESSION_TIMEOUT_SECS`），可按可用内存调整这两项限制；达到上限时先回收最久未用的空闲会话，全部忙碌时回收最久未用的会话。

## 相关文档

[代码解释器](/zh/daemon/basic/code) · [Node.js](/zh/daemon/basic/nodejs)
