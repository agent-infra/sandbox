# Windows 支持

在 Windows x86_64 上，运行 `aiod.exe` 即可执行命令和操作文件。需要控制桌面时，再启动 `computer-use.exe`。

## 本机启动

> [!NOTE]
> 仅使用文件或桌面接口时可直接启动 `aiod.exe`。如需通过 `/v1/powershell/*` 执行命令，请先安装 PowerShell 7（`pwsh.exe`，不会回退到系统自带的 5.1）：运行 `winget install --id Microsoft.PowerShell --source winget` 或从 [PowerShell Releases](https://github.com/PowerShell/PowerShell/releases) 安装 `.msi`。
> 安装后重开终端确认 `pwsh --version` 可用（仍不可用时将 `AIO_POWERSHELL_BIN` 设为 `pwsh.exe` 完整路径），再从该终端启动或重启 `aiod.exe`。

从 [发布记录](/zh/daemon/start/releases) 下载 `aiod.exe`，在下载目录启动即可：

```powershell
.\aiod.exe doctor
.\aiod.exe start --host 127.0.0.1 --port 18091
```

在另一个 PowerShell 窗口验证命令执行，返回 `7` 表示可用：

```powershell
$base = 'http://127.0.0.1:18091'
$result = Invoke-RestMethod "$base/v1/powershell/exec" -Method Post `
  -ContentType 'application/json' -Body '{"command":"$PSVersionTable.PSVersion.Major"}'
$result.data.stdout
```

> [!WARNING]
> 以上命令只允许本机访问。远程访问前请先配置 [鉴权](/zh/daemon/ops/deployment#鉴权与跨域)。

如需开机自启，参见 [Windows 服务](/zh/daemon/ops/deployment#windows-服务)。

## PowerShell 命令

每条命令独立运行，不支持交互输入。Windows 使用 `/v1/powershell/*`，不提供 `/v1/bash/*` 和 `/v1/shell/*`。

| 操作 | 接口 | 用法 |
| --- | --- | --- |
| 执行命令 | `POST /v1/powershell/exec` | 传入 `command`。长任务可设 `async_mode: true`，保存返回的 `data.command_id` |
| 查询结果 | `POST /v1/powershell/output` | 传入 `command_id`。若 `data.status` 仍为 `running`，继续查询 |
| 停止命令 | `POST /v1/powershell/kill` | 传入要停止的 `command_id` |

命令结束后，查看 `data.exit_code` 和 `data.stderr`。如果接口返回 503，用 `.\aiod.exe doctor` 检查 `exec.pwsh7` 是否已检测到 `pwsh.exe`。

## 文件操作

- [文件接口](/zh/daemon/basic/file) 建议使用绝对路径，例如 `C:/work/report.txt`。在 JSON 中也可写成 `"C:\\work\\report.txt"`。
- 替换多行文本时，请使用原文件的换行符。Windows 文件常用 `\r\n`。
- 命令和文件操作使用 aiod 运行账户的权限。Windows 不支持通过 `user` 切换账户。

## 启动桌面服务

登录要操作的 Windows 桌面，从 [发布记录](/zh/daemon/start/releases) 下载 `computer-use.exe`，在该用户的 PowerShell 窗口运行以下命令。

```powershell
$env:AIO_COMPUTER_USE_LISTEN = '127.0.0.1:18100'
.\computer-use.exe
```

如需自动启动，请将 `computer-use.exe` 配置为用户登录时运行的计划任务，选择「只在用户登录时运行」，并为任务设置相同的监听地址。Windows 服务无法访问用户桌面。

[桌面操作](/zh/daemon/basic/display) 返回 403 时，检查是否锁屏或出现 UAC 提示。截图和录屏需要登录用户能运行 `ffmpeg`。

## 浏览器连接

Windows 桌面镜像通过 8080 端口提供 [CDP 接入](/zh/daemon/basic/cdp)。从 `/cdp/json/version` 读取 `webSocketDebuggerUrl`。独立运行的 `aiod.exe` 不提供 CDP 代理，Windows 也不提供 `/v1/browser/info`。
