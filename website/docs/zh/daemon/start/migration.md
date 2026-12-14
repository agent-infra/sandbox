# 迁移指南

本页说明从 Python 版 AIO Sandbox 1.x 升级到基于 `aiod` 的新版本时需要注意的变更。

## 部署方式

- **继续使用容器镜像**：将镜像替换为 [发布记录](/zh/daemon/start/releases) 中的预构建镜像，继续通过 8080 端口网关访问。
- **直接接入已有环境**：在已有容器、虚拟机或开发机内安装独立 `aiod` 二进制（默认监听 18091 端口），见 [快速开始](/zh/daemon/start/quick-start)。

## 鉴权与跨域

1.x 的 ticket 和 JWT 校验已移除。仅配置了 `JWT_PUBLIC_KEY` 的部署需改用 `AIO_API_KEY`（预构建镜像同时兼容 `SANDBOX_API_KEY`），请求头传入 `Authorization: Bearer <key>` 或 `x-api-key: <key>`。

HTTP 与 WebSocket 共用来源校验：

- 设置 `AIO_ALLOWED_ORIGINS` 限制网页来源（优先于 `ORIGINS`）。
- 两者都未设置时允许全部来源。
- 设为空字符串或空列表会阻止启动。

## API 变更

### 命令与终端

- Linux 命令执行使用 `POST /v1/bash/exec`。每次调用启动独立的临时进程，命令中的 `cd` 与 `export` 只在本次进程生效；复用 `session_id` 会保留会话配置的 `exec_dir`，单次环境变量通过 `env` 传入。
- 交互式终端使用 `/v1/shell/*` 和 WebSocket `/v1/shell/ws`，基于原生 PTY，daemon 重启后需重建会话。
- Windows 命令执行改用 `POST /v1/powershell/exec`、`POST /v1/powershell/output` 和 `POST /v1/powershell/kill`，需要 PowerShell 7（`pwsh.exe`）。

### 文件

- `/v1/file/*` 遇到运行时文件系统错误时可能返回 HTTP 200 且 `success: false`，调用方需同时检查 HTTP 状态码与 `success`。
- 文件监听的 SSE 流地址为 `/v1/file/watch/{watcher_id}/events`，单次轮询使用 `POST /v1/file/watch/{watcher_id}/poll`，详见 [文件操作](/zh/daemon/basic/file)。

<a id="code"></a>

### 代码执行

- `/v1/code/execute` 与 `/v1/nodejs/execute` 默认无状态（`stateful: false`）。跨请求保留变量时，每次调用都需传 `"stateful": true` 并复用同一 `session_id`。
- `/v1/jupyter/execute` 传入非空 `session_id` 时仍默认有状态。当 `AIO_CODE_BACKEND=native` 时，`/v1/code/execute` 与 `/v1/jupyter/execute` 各自保存 Python 状态，不共享变量。

<a id="browser"></a>

### 浏览器

完整的浏览器能力（Chromium、CDP 网关与页面工具）由预构建镜像统一提供，用法见 [浏览器指南](/zh/guide/basic/browser) 与 [浏览器 API](/zh/daemon/basic/browser)。如需在独立部署中使用浏览器，直接连接环境提供的 CDP 入口即可；`/v1/browser/actions` 另需运行 `computer-use`。

<a id="desktop"></a>

### 桌面自动化

桌面操作统一使用 `/v2/computer/*`，由独立的 `computer-use` 进程提供，支持截图、29 种桌面动作、无障碍查询、应用管理和录屏，详见 [桌面自动化](/zh/daemon/basic/display)。清空 `AIO_COMPUTER_USE_URL` 会禁用桌面代理并返回 503。

<a id="mcp"></a>

### MCP

工具发现与调用统一走 `POST /mcp`，取代旧的 `/v1/mcp/*` 管理接口。`EXTRA_MCP_SERVERS` 支持注册本机回环地址上的无状态 Streamable HTTP 上游。升级后用 `tools/list` 核对工具列表，并检查 `tools/call` 返回的 `isError`。

## 1.x SDK 兼容性

旧 SDK 使用的大部分 `/v1/*` 路由继续可用，升级前对照 [API 参考](/zh/daemon/api) 核对以下差异：

- **已移除接口**：Node.js 会话的 PATCH 接口、技能增删改查、沙箱关闭钩子和运行时代理映射接口不再提供；容器内静态代理映射请改用 `PROXY_MAP`。
- **执行用户与文件属主**：Linux 默认执行账户由 `AIO_DEFAULT_USER` 控制。文件读写使用 `aiod` 进程权限；以 root 运行时，新建或原子替换文件会应用默认属主，`/v1/file/write` 可传 `sudo: true` 指定 root 属主。

升级后可检查 `/health` 与 `/v1/capabilities`，并抽检命令执行、文件读写和有状态代码执行。详细运维配置见 [部署指南](/zh/daemon/ops/deployment)。
