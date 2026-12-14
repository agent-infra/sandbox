# CDP 接入

![CDP 连接流程](/architecture/aiod-cdp-connect.svg)

通过 Chrome DevTools Protocol（CDP），可以用 Playwright、Puppeteer 或 DevTools 操作沙箱中的 Chromium。

## 预构建镜像

通过 8080 网关获取浏览器的 WebSocket 地址。

| 镜像 | 查询入口 | 地址字段 |
| :-- | :-- | :-- |
| Linux | `GET /v1/browser/info` | `data.cdp_url` |
| Windows | `GET /cdp/json/version` | `webSocketDebuggerUrl` |

Linux 网关还提供 `/cdp` 直连入口。用 `/cdp/json` 或 `/cdp/json/list` 查看页面，`/cdp/json/version` 查看浏览器信息，`/cdp/devtools/*` 连接指定目标。

连接前，先确认 Chromium 已运行，或所用网关支持在首次 CDP 连接时启动它。在桌面镜像中也可从 Browser 启动器打开 Chromium。Windows 镜像提供 `/cdp/*`，没有 `/v1/browser/info`。见 [Windows 支持](/zh/daemon/basic/windows#浏览器连接)。

## 连接浏览器

将返回的地址传给 Playwright 的 `connect_over_cdp` 或 Puppeteer 的 `browserWSEndpoint`。以下示例连接预构建 Linux 镜像并读取已打开的页面标题。

```python
from agent_sandbox import Sandbox
from playwright.sync_api import sync_playwright

client = Sandbox(base_url="http://127.0.0.1:8080")
cdp_url = client.browser.get_info().data.cdp_url

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(cdp_url)
    for page in browser.contexts[0].pages:
        print(page.title())
```

## 独立部署

先启动 Chromium 并开启远程调试。本机客户端可直接连接本地调试端点（默认 `127.0.0.1:9222`）。`aiod` 默认也连接该地址，不会启动 Chromium 或代理 `/cdp/*`。

若需通过网关或反向代理提供 `/cdp/*` 入口（例如供其他主机的客户端访问），按以下步骤配置。预构建镜像已包含该代理。

1. 转发 `/cdp/json/*`，将响应中的调试地址改为客户端可访问的地址。
2. 为 `/cdp/devtools/*` 转发 WebSocket，保留 `Upgrade` 和 `Connection` 请求头。
3. 设置 `X-Forwarded-Host`、`X-Forwarded-Proto` 和可选的 `X-Forwarded-Prefix`。使用 HTTPS 时，确认返回 `wss://` 地址。

## 文件下载

浏览器将文件保存到沙箱内。下载前调用 `Browser.setDownloadBehavior`，将 `behavior` 设为 `allow`，并在 `downloadPath` 中指定沙箱目录。

等浏览器下载完成后，用 `GET /v1/file/download` 取回文件。以下示例从本机运行的预构建镜像中取回 `/tmp/downloads/report.pdf`。

```bash
curl -fsS --get "http://127.0.0.1:8080/v1/file/download" \
  --data-urlencode "path=/tmp/downloads/report.pdf" -o report.pdf
```

## 鉴权

网关启用 API Key 且 WebSocket 客户端无法设置请求头时，可用 `?api_key=<key>` 传入密钥。用此参数查询 `GET /v1/browser/info`，返回的 `cdp_url` 会保留密钥。

> [!WARNING]
> 含密钥的 CDP 地址不能写入日志。Chromium 调试端口（默认 9222）没有鉴权，请勿向不可信网络开放。

## 自定义镜像

安装 Chromium，为 `/dev/shm` 分配足够空间，并确认 Chromium 沙箱可用。以非 root 账户启动 Chromium 并开启远程调试。下面的命令适用于已有图形会话；在无桌面的环境中运行无头浏览器时，可添加 `--headless`。

```bash
chromium --remote-debugging-address=127.0.0.1 \
  --remote-debugging-port=9222 \
  --user-data-dir="$HOME/.config/browser"
```

## 相关文档

[Playwright 与 Puppeteer 示例](/zh/daemon/examples/browser-cdp) · [浏览器 API](/zh/daemon/basic/browser) · [浏览器指南](/zh/guide/basic/browser) · [文件操作](/zh/daemon/basic/file)
