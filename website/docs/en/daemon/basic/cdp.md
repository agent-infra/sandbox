# CDP Access

![CDP connection](/architecture/aiod-cdp-connect.svg)

Use the Chrome DevTools Protocol (CDP) to connect Playwright, Puppeteer, or DevTools to Chromium in the sandbox.

## Prebuilt images

Use the gateway on port 8080 to get the browser's WebSocket URL.

| Image | Discovery endpoint | URL field |
| :-- | :-- | :-- |
| Linux | `GET /v1/browser/info` | `data.cdp_url` |
| Windows | `GET /cdp/json/version` | `webSocketDebuggerUrl` |

The Linux gateway also accepts direct connections at `/cdp`. List pages at `/cdp/json` or `/cdp/json/list`, inspect browser details at `/cdp/json/version`, and connect to a target at `/cdp/devtools/*`.

Before connecting, verify that Chromium is running or that your gateway is configured to launch it on the first CDP connection. In the desktop image, you can also open Chromium from the Browser launcher. Windows images expose `/cdp/*` and omit `/v1/browser/info`. See [Windows support](/daemon/basic/windows#browser-access).

## Browser connection

Pass the returned URL to Playwright's `connect_over_cdp` or Puppeteer's `browserWSEndpoint`. This example connects to a prebuilt Linux image and prints the titles of its open pages.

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

## Standalone deployment

Start Chromium with remote debugging enabled. Local clients can connect directly to its debugging endpoint (`127.0.0.1:9222` by default). Standalone `aiod` connects to the same address by default and does not launch Chromium or proxy `/cdp/*`.

If you expose CDP through a gateway or reverse proxy under `/cdp/*` (for example, for clients on other hosts), configure it as follows. Prebuilt images include this proxy.

1. Forward `/cdp/json/*` and rewrite debugger URLs in the response to addresses the client can reach.
2. Forward WebSocket connections for `/cdp/devtools/*` and preserve the `Upgrade` and `Connection` headers.
3. Set `X-Forwarded-Host`, `X-Forwarded-Proto`, and optionally `X-Forwarded-Prefix`. With HTTPS, check that the returned URL starts with `wss://`.

## Downloads

Chromium saves files inside the sandbox. Before starting a download, call `Browser.setDownloadBehavior` with `behavior` set to `allow` and `downloadPath` set to a directory in the sandbox.

After the download finishes, retrieve the file with `GET /v1/file/download`. For a prebuilt image running locally, this copies `/tmp/downloads/report.pdf` to your machine.

```bash
curl -fsS --get "http://127.0.0.1:8080/v1/file/download" \
  --data-urlencode "path=/tmp/downloads/report.pdf" -o report.pdf
```

## Authentication

If the gateway requires an API key and the WebSocket client cannot set headers, pass `?api_key=<key>`. Querying `GET /v1/browser/info` with this parameter preserves the key in the returned `cdp_url`.

> [!WARNING]
> Keep CDP URLs containing keys out of logs. Keep Chromium's unauthenticated debugging port (9222 by default) off untrusted networks.

## Custom images

Install Chromium, allocate enough space for `/dev/shm`, and verify Chromium sandboxing works. Run Chromium as a non-root user with remote debugging enabled. The command below opens a browser in an existing graphical session. To run without a desktop, add `--headless`.

```bash
chromium --remote-debugging-address=127.0.0.1 \
  --remote-debugging-port=9222 \
  --user-data-dir="$HOME/.config/browser"
```

## Related documentation

[Playwright and Puppeteer examples](/daemon/examples/browser-cdp) · [Browser API](/daemon/basic/browser) · [Browser guide](/guide/basic/browser) · [File operations](/daemon/basic/file)
