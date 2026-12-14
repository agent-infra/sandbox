# 错误处理

1. 检查 HTTP 状态码。所有接口都可能在返回结果前拒绝请求。
2. 普通 REST 接口返回 JSON 时，检查 `success`，再读命令退出码、文件错误类型等结果字段。
3. 下载和截图成功时，直接读取响应字节。
4. 对于 MCP，先检查顶层 JSON-RPC `error`。`tools/call` 返回 `result` 时，再检查 `result.isError` 和 `result.content`。

## 错误分类

| 操作 | 如何判断结果 |
| :-- | :-- |
| 执行命令 | HTTP 200 时查看 `data.status`。`completed` 时读 `data.exit_code`，非零表示命令失败 |
| 执行代码 | 异常或超时返回 200 和 `success: false`。查看 `data.status` 和 `data.outputs` 中的错误 |
| 浏览器 | CDP 不可用时截图和页面操作返回 503。`/v1/browser/info` 仍可能返回 200 和空元数据 |
| 桌面操作 | 单次输入被拒绝时返回 403。批量操作可能返回 200，用 `data.failed_index` 定位失败项 |
| 文件下载 | 200 或 206 返回文件字节。失败时检查状态码，包括 404、409 和 416 |

网关按索引激活或关闭浏览器标签页时，索引越界可返回 200 和 `success: false`。独立运行的 `aiod` 找不到目标标签页时返回 404。

命令同步等待到达 `timeout` 时可能返回 `running`。长任务可设 `async_mode: true`，再查询结果。原生 Python 或 Node.js 解释器执行代码超时后会重置会话。

### 未知 ID

| 接口 | 返回结果 |
| :-- | :-- |
| `/v1/shell/view`、`/v1/file/watch/{id}/events` | 404。文件事件流尚未打开 |
| `DELETE /v1/shell/sessions/{id}` | 200，`success: false` |
| `/v1/shell/ws` | 完成 101 握手后发送 `terminal_session_not_found` 错误帧，然后关闭连接 |

## 响应结构

多数 REST JSON 响应包含 `success`、`message` 和 `data`。操作失败时读取 `message`，若有 `hint`，也可查看处理建议。单次桌面操作还在顶层返回 `status` 和 `screenshot`。

## 校验错误

收到 422 时，从 `errors[]` 读取 `location`、`message` 和 `type`。例如，请求体缺少 `command` 时，位置为 `["body", "command"]`。

缺少查询参数 `path` 时，位置为 `["query", "path"]`。查询参数类型错误时，位置为 `["query"]`。空请求体按 `{}` 校验。

## 文件错误

- 读取不存在的文件返回 200 和 `success: false`。`data.error_type` 为 `not_found`，`data.errno_name` 为 `ENOENT`。
- `str_replace_editor` 找不到匹配文本时返回 400。`replace` 无匹配时返回 200、`success: true` 和 `data.replaced_count: 0`，执行失败时返回 200 和 `success: false`。

## HTTP 状态码

| 状态码 | 常见原因 |
| :-- | :-- |
| 400 | 操作参数无效，或终端正忙 |
| 401 | 已配置 `AIO_API_KEY`，请求缺少有效密钥 |
| 403 | `Origin` 被拒绝，或操作系统拒绝桌面输入 |
| 404 | 路由、文件、会话或监听器不存在 |
| 409 | 下载使用 `change_policy=abort`，文件在下载期间被修改 |
| 413 | 请求体超限。普通 JSON 上限为 2 MiB，文件写入为 64 MiB，MCP、代码执行和 PowerShell 执行为 8 MiB |
| 416 | 请求的下载范围无效 |
| 422 | JSON 语法错误，或字段缺失、类型错误、枚举值无效 |
| 429 | 并发文件监听器超过 128 个 |
| 501 | 主机缺少 Jupyter 后端，或内嵌内核不支持请求的操作 |
| 503 | 解释器、CDP 或桌面服务不可用，或等待文件事件超时 |

## MCP 错误

`/mcp` 的 JSON-RPC 错误码包括 `-32700`（JSON 无效）、`-32601`（未知方法）和 `-32602`（未知工具）。工具执行失败可返回 HTTP 200 和 `result.isError: true`，错误详情在 `result.content`。

## 客户端处理

将 `BASE_URL` 设为沙箱地址。如果 Python SDK 解析文件错误响应时抛出 `ValidationError`，可通过 HTTP 读取原始 JSON，检查 `success` 和 `data.error_type`。下方示例用 `httpx` 读取文件响应 JSON，再用 SDK 检查命令和代码的结果。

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

TypeScript SDK 用 `ok` 区分请求成功与失败。进入成功分支后，再检查 `body.success` 和返回数据。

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

### 重试

| 何时重试 | 处理方式 |
| :-- | :-- |
| `data.retryable: true` 或暂时性 503 | 稍后重试。若缺少依赖，先修复配置 |
| 429 | 延长每次重试的间隔 |
| 400、401、403、404、409、413、416、422 | 修正请求、权限或资源状态后再试 |

## 相关文档

[文件操作](/zh/daemon/basic/file#错误处理) · [命令执行](/zh/daemon/basic/bash) · [交互式终端](/zh/daemon/basic/shell) · [鉴权](/zh/daemon/basic/authentication)
