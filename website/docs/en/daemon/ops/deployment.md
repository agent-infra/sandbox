# Deployment Guide

This guide covers installing, checking, supervising and configuring standalone `aiod` (default port 18091).

## Installation

### Linux

The installer downloads with `curl` or `wget`, verifies `SHA256SUMS` with `sha256sum` or `shasum`, and uses `install` to copy the binary:

```bash
curl -fsSL https://aio-static.tos-cn-beijing.volces.com/install.sh | sh
# or with wget:
# wget -qO- https://aio-static.tos-cn-beijing.volces.com/install.sh | sh

aiod version
```

The installer detects architecture automatically. It installs to `~/.local/bin` for regular users and `/usr/local/bin` for root; follow its `PATH` instructions. Optional variables:

- `AIOD_VERSION=<version>`: pin a release (see [Releases](/daemon/start/releases))
- `AIOD_INSTALL_DIR=/usr/local/bin`: custom install directory
- `AIOD_WITH_COMPUTER_USE=1`: also install `computer-use`

### Windows

Download `aiod.exe` from [Releases](/daemon/start/releases). For desktop use, also download `computer-use.exe`. Copy the SHA-256 value shown for each file on the release page and compare it with `Get-FileHash -Algorithm SHA256` before running. Command execution requires PowerShell 7 (`pwsh.exe`), and `computer-use.exe` runs inside an interactive desktop session.

## Environment checks

```bash
aiod doctor --json
aiod doctor --require runtime.dir,exec.bash --json
```

On Windows, run `.\aiod.exe doctor --require exec.pwsh7 --json`. Offline mode has zero side effects (no disk writes, network calls, or subprocesses).

| Exit code | Meaning |
| --- | --- |
| 0 | All checks passed |
| 1 | One or more checks failed |
| 2 | Invalid arguments or configuration |

## Service setup

`aiod start` runs in the foreground; run it under a system supervisor. The Linux examples below assume `/usr/local/bin/aiod`; replace it with your actual installation path.

> [!WARNING]
> `aiod` listens on `0.0.0.0` by default. When `AIO_API_KEY` is unset, pass `--host 127.0.0.1` explicitly or place `aiod` behind an authenticating gateway.

### systemd

Save the following unit as `/etc/systemd/system/aiod.service`. To enable authentication, create a separate `/etc/aiod.env` containing `AIO_API_KEY=<key>` and restrict read access to that file:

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

Reload systemd and start the service:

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

### Windows service

Place `aiod.exe` in `C:\Program Files\aiod` and register the service from an elevated PowerShell prompt:

```powershell
$command = '"C:\Program Files\aiod\aiod.exe" service-run --host 127.0.0.1 --port 18091'
New-Service -Name aiod -BinaryPathName $command -StartupType Automatic
sc.exe failure aiod reset= 86400 actions= restart/5000/restart/5000/restart/30000
Start-Service aiod
```

To enable authentication, set `AIO_API_KEY` in the service environment. Logs are written to `%ProgramData%\aiod\logs\aiod.log`. See [Windows Support](/daemon/basic/windows) for desktop setup.

## Container deployment

Copy the matching `aiod` binary into your existing image:

```dockerfile
FROM your-base-image
COPY --chmod=0755 aiod /usr/local/bin/aiod
EXPOSE 18091
CMD ["/usr/local/bin/aiod", "start"]
```

Ensure the container reaps exited child processes; with Docker, use `--init` if the image has no init process. On a read-only root container (`--read-only`), mount a writable runtime directory for the daemon user (for example `--tmpfs /run/aiod:rw,mode=0700,uid=1000,gid=1000 -e AIO_RUNTIME_DIR=/run/aiod`), and set `AIO_PTY_RUNTIME_DIR` to a short writable path if the runtime path exceeds the 100-byte Unix socket budget.

## Auth and CORS

- Authentication is off by default; set `AIO_API_KEY` to enable it and send `Authorization: Bearer <key>` or `x-api-key: <key>` on protected requests.
- When an API key is configured, include it when scraping `/metrics`; `/`, `/health`, `/v1/ping`, and OpenAPI document paths remain accessible without a key.
- Set `AIO_ALLOWED_ORIGINS` to a comma-separated list or a JSON array. If it is unset, `aiod` reads `ORIGINS`; all origins are allowed when both are unset, and an explicit empty string or empty array prevents startup.

## Command isolation

On Linux, `run-as` is the default command isolator; `bwrap` can be enabled for non-root commands via environment variables (root commands skip it):

- `AIO_EXEC_ISOLATOR`: defaults to `run-as`; accepts `bwrap` or `auto`. If the startup probe fails, `bwrap` refuses to start and `auto` falls back to `run-as`.
- `AIO_BWRAP_RW_PATHS`: optional comma-separated existing paths to bind writable (defaults include `/tmp`, the target user's home directory, and the working directory).
- `AIO_RUN_AS_NO_NEW_PRIVS`: on Linux, setting `true` applies `no_new_privs` when `run-as` switches users; it does not apply to commands launched directly under the same UID.

> [!WARNING]
> To enable `bwrap` for non-root commands, the host policy must permit namespace creation and filesystem mounts. Avoid granting container privileges solely for `bwrap`.

## Environment variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `AIO_HOST` | `0.0.0.0` | Bind address |
| `AIO_PORT` | `18091` | Listen port |
| `AIO_RUNTIME_DIR` | Automatic | Runtime files and sockets |
| `AIO_PTY_RUNTIME_DIR` | Unset | Custom parent directory for private Unix PTY session sockets outside `/tmp` (checked read-only by `aiod doctor`) |
| `AIO_DEFAULT_USER` | Daemon account | Default Linux execution account, also used to determine file ownership on writes |
| `AIO_FILE_TREE_ROOT` | Unset | Dedicated daemon-owned `0700` root directory enabling Unix `GET`/`PUT /v1/file/tree` USTAR transfers |
| `AIO_EXEC_ISOLATOR` | `run-as` | Linux non-root command isolation (`run-as`, `bwrap`, `auto`; see [Command isolation](#command-isolation)) |
| `AIO_RUN_AS_NO_NEW_PRIVS` | Unset | Controls `no_new_privs` when `run-as` switches users |
| `AIO_COMPUTER_USE_URL` | `http://127.0.0.1:18100` | Desktop worker URL; empty disables proxying |
| `AIO_RUST_LOG_LEVEL` | `info` | Log filter; see [Observability](/daemon/basic/observability) |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Unset | OTLP trace destination |

## Troubleshooting

| Status | What to check |
| --- | --- |
| 401 | Verify API key configuration and request headers. |
| 403 | Check the request's `Origin` against the effective origin list (`AIO_ALLOWED_ORIGINS`, or fallback `ORIGINS`). |
| 501 | For Jupyter execution, check `ipykernel` on Linux builds with embedded kernel support; the Windows release requires a compatible `AIO_JUPYTER_ENDPOINT`. Session `interrupt` and `restart` require an external backend. |
| 503 | Inspect `/v1/capabilities` for the interpreter, PowerShell 7, browser or desktop worker. |

See [API reference](/daemon/api).
