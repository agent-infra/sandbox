# Windows Support

On Windows x86_64, run `aiod.exe` to execute commands and manage files. Start `computer-use.exe` only if you need desktop control.

## Local setup

> [!NOTE]
> For file or desktop operations alone, start `aiod.exe` directly. For `/v1/powershell/*` commands, install PowerShell 7 first (`pwsh.exe`; `aiod` does not fall back to 5.1) via `winget install --id Microsoft.PowerShell --source winget` or the `.msi` from [PowerShell Releases](https://github.com/PowerShell/PowerShell/releases).
> Reopen your terminal and verify `pwsh --version` (if still unavailable, set `AIO_POWERSHELL_BIN` to the full path to `pwsh.exe`), then start or restart `aiod.exe` from that terminal.

Download `aiod.exe` from [Releases](/daemon/start/releases) and start it from the download directory:

```powershell
.\aiod.exe doctor
.\aiod.exe start --host 127.0.0.1 --port 18091
```

Verify command execution in a second PowerShell window (`7` confirms PowerShell 7 is active):

```powershell
$base = 'http://127.0.0.1:18091'
$result = Invoke-RestMethod "$base/v1/powershell/exec" -Method Post `
  -ContentType 'application/json' -Body '{"command":"$PSVersionTable.PSVersion.Major"}'
$result.data.stdout
```

> [!WARNING]
> This example accepts local connections only. Configure [authentication](/daemon/ops/deployment#auth-and-cors) before allowing remote access.

For automatic startup, see [Windows service](/daemon/ops/deployment#windows-service).

## PowerShell commands

Each command runs independently without interactive input. Windows uses `/v1/powershell/*` and does not expose `/v1/bash/*` or `/v1/shell/*`.

| Action | Endpoint | Usage |
| --- | --- | --- |
| Run | `POST /v1/powershell/exec` | Send `command`. For long tasks, set `async_mode: true` and save `data.command_id` |
| Read output | `POST /v1/powershell/output` | Send `command_id`. Keep polling while `data.status` is `running` |
| Stop | `POST /v1/powershell/kill` | Send the `command_id` of the command to stop |

When the command finishes, check `data.exit_code` and `data.stderr`. If execution returns 503, run `.\aiod.exe doctor` to verify `exec.pwsh7` detected `pwsh.exe`.

## Files

- Use absolute paths with the [file API](/daemon/basic/file), such as `C:/work/report.txt` or `"C:\\work\\report.txt"` in JSON.
- Match the original line endings when replacing multiple lines. Windows files often use `\r\n`.
- Commands and file operations use the account running aiod. Windows does not support switching accounts with `user`.

## Desktop service startup

Sign in to the Windows desktop you want to control. Download `computer-use.exe` from [Releases](/daemon/start/releases) and run it in that user's PowerShell window.

```powershell
$env:AIO_COMPUTER_USE_LISTEN = '127.0.0.1:18100'
.\computer-use.exe
```

For automatic startup, create a scheduled task triggered at logon. Select “Run only when user is logged on” and set the same listen address for the task. Windows services cannot access the user's desktop.

If [desktop actions](/daemon/basic/display) return 403, check for a locked screen or a UAC prompt. Screenshots and recordings require `ffmpeg` on the signed-in user's `PATH`.

## Browser access

Windows desktop images provide [CDP access](/daemon/basic/cdp) on port 8080. Read `webSocketDebuggerUrl` from `/cdp/json/version`. Standalone `aiod.exe` does not proxy CDP, and Windows does not expose `/v1/browser/info`.
