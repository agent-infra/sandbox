# 部署指南

本页介绍独立部署 `aiod` 的安装、环境检查、进程托管与常用配置（默认端口 18091）。

## 安装

### Linux

安装脚本使用 `curl` 或 `wget` 下载，用 `sha256sum` 或 `shasum` 校验 `SHA256SUMS`，并需要系统提供 `install`：

```bash
curl -fsSL https://aio-static.tos-cn-beijing.volces.com/install.sh | sh
# 或使用 wget：
# wget -qO- https://aio-static.tos-cn-beijing.volces.com/install.sh | sh

aiod version
```

脚本会自动识别架构；普通用户默认安装到 `~/.local/bin`，root 默认安装到 `/usr/local/bin`，按提示将安装目录加入 `PATH`。常用环境变量：

- `AIOD_VERSION=<version>`：固定指定版本（见 [发布记录](/zh/daemon/start/releases)）
- `AIOD_INSTALL_DIR=/usr/local/bin`：自定义安装目录
- `AIOD_WITH_COMPUTER_USE=1`：同时安装 `computer-use`

### Windows

从 [发布记录](/zh/daemon/start/releases) 下载 `aiod.exe`；需要桌面能力时一并下载 `computer-use.exe`。复制发布页上各文件的 SHA-256 值，用 `Get-FileHash -Algorithm SHA256` 计算本地哈希并逐一核对后运行。Windows 命令执行需要 PowerShell 7（`pwsh.exe`），`computer-use.exe` 需在交互式桌面会话中启动。

## 环境检查

```bash
aiod doctor --json
aiod doctor --require runtime.dir,exec.bash --json
```

Windows 使用 `.\aiod.exe doctor --require exec.pwsh7 --json`。默认离线模式无副作用（不写盘、不连网、不起子进程）。

| 退出码 | 含义 |
| --- | --- |
| 0 | 检查通过 |
| 1 | 检查未通过 |
| 2 | 参数或配置错误 |

## 系统服务

`aiod start` 在前台运行，建议通过系统服务托管。以下 Linux 示例假定二进制位于 `/usr/local/bin/aiod`，请按实际安装路径调整。

> [!WARNING]
> `aiod` 默认监听 `0.0.0.0`。未配置 `AIO_API_KEY` 时，请显式传 `--host 127.0.0.1`，或部署在自带鉴权的网关之后。

### systemd

将以下服务单元保存为 `/etc/systemd/system/aiod.service`。如需开启鉴权，另建 `/etc/aiod.env`，写入 `AIO_API_KEY=<密钥>` 并限制该文件的读取权限：

```ini
[Unit]
Description=aiod sandbox daemon
After=network.target

[Service]
EnvironmentFile=-/etc/aiod.env
ExecStart=/usr/local/bin/aiod start --host 127.0.0.1 --port 18091
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

重新加载配置并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now aiod
```

### supervisord

```ini
[program:aiod]
command=/usr/local/bin/aiod start --host 127.0.0.1 --port 18091
autorestart=true
stdout_logfile=/var/log/aiod.log
redirect_stderr=true
```

### Windows 服务

将 `aiod.exe` 放到 `C:\Program Files\aiod`，以管理员身份在 PowerShell 注册原生服务：

```powershell
$command = '"C:\Program Files\aiod\aiod.exe" service-run --host 127.0.0.1 --port 18091'
New-Service -Name aiod -BinaryPathName $command -StartupType Automatic
sc.exe failure aiod reset= 86400 actions= restart/5000/restart/5000/restart/30000
Start-Service aiod
```

如需开启鉴权，在服务环境中设置 `AIO_API_KEY`。服务日志位于 `%ProgramData%\aiod\logs\aiod.log`，桌面配置见 [Windows 支持](/zh/daemon/basic/windows)。

## 容器部署

将对应架构的 `aiod` 打入已有镜像即可：

```dockerfile
FROM your-base-image
COPY --chmod=0755 aiod /usr/local/bin/aiod
EXPOSE 18091
CMD ["/usr/local/bin/aiod", "start"]
```

容器需要回收已退出的子进程；使用 Docker 且镜像没有 init 时，可添加 `--init`。在只读根容器（`--read-only`）中，请为运行用户挂载可写运行目录（例如 `--tmpfs /run/aiod:rw,mode=0700,uid=1000,gid=1000 -e AIO_RUNTIME_DIR=/run/aiod`）；若运行目录路径较长，可另设较短的可写 `AIO_PTY_RUNTIME_DIR` 以满足 Unix 套接字 100 字节路径上限。

## 鉴权与跨域

- 鉴权默认关闭；按需设置 `AIO_API_KEY` 开启鉴权，请求携带 `Authorization: Bearer <key>` 或 `x-api-key: <key>`。
- 启用 API Key 后，`/metrics` 需要携带密钥；`/`、`/health`、`/v1/ping` 和 OpenAPI 文档路径免密钥访问。
- `AIO_ALLOWED_ORIGINS` 支持逗号分隔的来源或 JSON 数组。未设置时回退读取 `ORIGINS`；两者均未设置时允许全部来源，显式设为空字符串或空数组会导致启动失败。

## 命令隔离

在 Linux 上，命令隔离默认使用 `run-as`，可通过环境变量为非 root 命令启用 `bwrap`（对 root 命令自动跳过）：

- `AIO_EXEC_ISOLATOR`：默认 `run-as`，可选 `bwrap` 或 `auto`。启动检查失败时，`bwrap` 模式拒绝启动，`auto` 模式回退到 `run-as`。
- `AIO_BWRAP_RW_PATHS`：可选，逗号分隔的额外可写已有路径（默认绑定 `/tmp`、目标用户主目录与当前工作目录）。
- `AIO_RUN_AS_NO_NEW_PRIVS`：在 Linux 上设为 `true` 时，会在 `run-as` 切换用户时为子进程设置 `no_new_privs`；同 UID 直接启动时不生效。

> [!WARNING]
> 若需为非 root 命令启用 `bwrap`，宿主策略须允许创建命名空间和挂载文件系统。请勿仅为此授予容器特权。

## 环境变量

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `AIO_HOST` | `0.0.0.0` | 监听地址 |
| `AIO_PORT` | `18091` | 监听端口 |
| `AIO_RUNTIME_DIR` | 自动选择 | 运行时文件与套接字目录 |
| `AIO_PTY_RUNTIME_DIR` | 未设置 | 将私有 Unix PTY 会话目录移出 `/tmp`（`aiod doctor` 以只读方式按相同策略校验） |
| `AIO_DEFAULT_USER` | daemon 账户 | Linux 默认执行账户，也用于确定写入文件的属主 |
| `AIO_FILE_TREE_ROOT` | 未设置 | 启用 Unix `GET`/`PUT /v1/file/tree` 目录树传输的专用 `0700` 根目录（归 daemon 所有） |
| `AIO_EXEC_ISOLATOR` | `run-as` | Linux 非 root 命令隔离模式（`run-as`、`bwrap`、`auto`，见 [命令隔离](#命令隔离)） |
| `AIO_RUN_AS_NO_NEW_PRIVS` | 未设置 | 控制 `run-as` 切换用户时的提权限制（`no_new_privs`） |
| `AIO_COMPUTER_USE_URL` | `http://127.0.0.1:18100` | 桌面进程地址，留空会关闭连接 |
| `AIO_RUST_LOG_LEVEL` | `info` | 日志过滤级别，详见 [可观测性](/zh/daemon/basic/observability) |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | 未设置 | OTLP 链路追踪目标 |

## 故障排查

| 状态码 | 排查方向 |
| --- | --- |
| 401 | 检查 API Key 配置与请求头。 |
| 403 | 检查请求的 `Origin` 与生效的来源列表（`AIO_ALLOWED_ORIGINS` 或回退的 `ORIGINS`）。 |
| 501 | Jupyter 执行返回 501 时，支持内嵌内核的 Linux 版本检查 `ipykernel`，Windows 发行版需配置兼容的 `AIO_JUPYTER_ENDPOINT`；会话的 `interrupt` 和 `restart` 仅由外部后端提供。 |
| 503 | 调用 `/v1/capabilities` 检查解释器、PowerShell 7、浏览器或桌面进程状态。 |

参见 [API 参考](/zh/daemon/api)。
