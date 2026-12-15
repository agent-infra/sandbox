# 系统架构

![aiod 将客户端请求转交给本机工具](/architecture/aiod-overview.svg)

`aiod` 运行在智能体需要操作的目标环境中，通过 HTTP、WebSocket 和 MCP 暴露工具接口。容器或虚拟机的生命周期、资源配额与租户隔离由宿主平台负责。

## 部署形态

- **独立部署**：将 `aiod` 单二进制直接安装到已有容器、虚拟机或主机，客户端直连其提供的 HTTP / WebSocket / MCP 服务，沿用现有工具链和文件。
- **[预构建 Linux 镜像](/zh/daemon/start/quick-start#预构建镜像)**：网关统一对外提供接口，内部将核心工具请求转发给 `aiod`，同时集成浏览器网关、查看器与可选桌面环境。

[API 参考](/zh/daemon/api) 覆盖 `/v1/*`、桌面自动化 `/v2/computer/*` 与 `POST /mcp`。运行时可通过 `/v1/openapi.json` 获取当前平台的接口定义，独立部署也可执行 `aiod print-openapi`。具体端口与启动参数见 [快速开始](/zh/daemon/start/quick-start) 和 [部署指南](/zh/daemon/ops/deployment)。

## 能力分层与依赖

`aiod` 内置文件、命令、终端、代码执行与 MCP 工具；浏览器与桌面能力按需叠加，缺少任一后端不影响其他能力运行。

![运行时依赖及其对应接口](/architecture/aiod-capabilities.svg)

| 分类 | 能力与运行依赖 | 主要接口 |
| --- | --- | --- |
| 核心工具能力 | 文件操作（本地文件系统） | `/v1/file/*` |
| 核心工具能力 | 命令与终端（Linux `bash` / `sh`、可写 `/tmp` 与子进程回收；Windows PowerShell 7 `pwsh.exe`） | `/v1/bash/*`、`/v1/powershell/*`、`/v1/shell/*` |
| 核心工具能力 | 代码执行（Python / Node.js / 可选 Jupyter） | `/v1/code/*`、`/v1/nodejs/*`、`/v1/jupyter/*` |
| 核心工具能力 | MCP 工具服务（内置工具及可选本机无状态 HTTP 上游） | `POST /mcp` |
| 镜像能力 | 浏览器使用（预构建镜像内置 Chromium 与网关，支持 CDP 连接与页面自动化） | `/v1/browser/*`、`/cdp/*` |
| 镜像能力 | 桌面使用（交互图形会话中的 `computer-use` 进程） | `/v2/computer/*`、`/v1/browser/actions`、`/v1/display/record` |

> [!NOTE]
> 在 [Windows](/zh/daemon/basic/windows) 上，`aiod.exe` 可作为系统服务运行在 Session 0，`computer-use.exe` 需运行在已登录用户的桌面会话中。留空或关闭 `AIO_COMPUTER_USE_URL` 会禁用桌面代理。

## 会话与状态模型

- **命令执行**：每次 `/v1/bash/exec` 都会启动独立的临时进程；需要在多条命令之间保留目录和环境变量时，改用 `/v1/shell/*` 交互式终端。
- **代码执行**：`/v1/code/execute` 与 `/v1/nodejs/execute` 默认无状态；需要跨调用保留变量时，每次请求都传入 `stateful: true` 并复用同一 `session_id`。当 `AIO_CODE_BACKEND=native` 时，`/v1/code/execute` 与 `/v1/jupyter/execute` 各自保存会话状态，不共享变量。
- **进程重启**：daemon 重启后，终端会话、代码会话、文件监听与编辑撤销历史都会清空，重要产出应写入持久化存储。

## 权限与安全边界

![daemon 账户与请求指定的用户](/architecture/aiod-permission-model.svg)

- **执行账户**：Linux 上由 `AIO_DEFAULT_USER` 指定默认执行账户；命令和原生代码解释器支持通过 `user` 指定单次执行账户，内嵌 Python 内核沿用默认账户，Windows 不支持按请求切换账户。
- **文件权限**：文件读写使用 `aiod` 进程权限。Linux 上以 root 运行时，新建或原子替换文件会应用默认属主，`/v1/file/write` 可用 `sudo: true` 指定 root 为属主。
- **访问控制**：使用 `AIO_API_KEY` 验证调用方身份，使用 `AIO_ALLOWED_ORIGINS` 限制浏览器来源。daemon 与 CDP 入口仅应对可信网络开放，详见 [部署指南](/zh/daemon/ops/deployment)。

## 就绪与探测

- 启动前：运行 `aiod doctor --json` 做离线环境检查（无副作用）。
- 存活检查：请求 `GET /health`。
- 能力探测：派发任务前调用 `GET /v1/capabilities`（见 [沙箱信息](/zh/daemon/basic/sandbox)），按实际就绪状态决定可调用的工具。

## 性能参考

以下数据在同一台 Linux x86_64 主机上测得（单容器限制 `0.5 CPU / 512 MiB`），对比新版预构建镜像（`aiod`）与历史 1.x Python 镜像：

| 指标 | 新版预构建镜像（`aiod`） | 1.x Python 镜像 |
| --- | ---: | ---: |
| 进程冷启动 → `/health`（中位数） | 1.85 s | 7.30 s |
| `/health` → 首条命令（中位数） | 6.3 ms | 147.0 ms |
| 空闲常驻内存（cgroup `anon`） | 31.4 MiB | 241.8 MiB |
| 单并发 Python 有状态执行（P50 / P99） | 0.59 / 1.01 ms | 9.58 / 70.80 ms |
| 单并发 Bash `echo`（P50 / P99） | 4.17 / 60.28 ms | 18.03 / 98.22 ms |
| 32 并发 × 30 s 混合吞吐（0 错误） | 85.7 ops/s | 30.5 ops/s |
| 32 并发整体延迟（P50 / P99） | 250.8 / 2,273 ms | 703.5 / 3,495 ms |
| 32 并发内存峰值（cgroup `peak`） | 166.2 MiB | 296.0 MiB |
