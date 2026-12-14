# 鉴权

`aiod` 默认不开启鉴权，所有路由开放访问，仅适合本机使用。生产环境或需要非本机访问时，用 `AIO_API_KEY` 验证调用方身份，用 `AIO_ALLOWED_ORIGINS` 限制浏览器来源。

## API Key 鉴权

启动时通过 `--api-key` 或 `AIO_API_KEY` 设置密钥。预构建镜像还接受 `SANDBOX_API_KEY`，两者同时设置时以 `SANDBOX_API_KEY` 为准。

```bash
aiod start --api-key my-secret-key
# 等价写法
AIO_API_KEY=my-secret-key aiod start
```

请求可任选一种方式携带密钥：

```bash
curl "$BASE_URL/v1/sandbox" -H "Authorization: Bearer my-secret-key"
curl "$BASE_URL/v1/sandbox" -H "x-api-key: my-secret-key"
curl "$BASE_URL/v1/sandbox?api_key=my-secret-key"
```

> [!WARNING]
> URL 中的密钥可能进入访问日志、浏览器历史和 `Referer`。仅在无法设置请求头时（如浏览器原生 WebSocket 或 VNC 页面）使用 `?api_key=`。

启用 API Key 后，受保护的 HTTP 请求和 WebSocket 握手须携带有效密钥，否则返回 401。以下路径可匿名访问：

- `/`、`/health`、`/v1/ping`
- OpenAPI 文档：`/openapi.json`、`/v1/openapi.json`、`/v2/openapi.json`

豁免按规范化后的精确路径匹配：子路径（如 `/health/details`）、尾部斜杠、编码分隔符（`%2f`、`%5c`）及 `..` 变体均需鉴权。访问 `/metrics` 等受保护接口时须携带有效密钥。

## 跨域与请求链路

![Origin 校验、API Key 与凭证隔离](/architecture/aiod-auth-cors.svg)

`aiod` 与 `computer-use` 对 HTTP 请求和 WebSocket 握手先做 Origin 校验，再做 API Key 鉴权。允许的来源由 `AIO_ALLOWED_ORIGINS` 配置：

- 取值：`*`、逗号分隔列表（`https://app.example,https://admin.example`）或 JSON 数组。
- 回退：未设置时读取 `ORIGINS`；两者均未设置时允许所有来源。
- 拒启：显式设为空值（`""`、`[]`）、含空元素或将 `*` 与具体来源混写时拒绝启动，且不回退到 `ORIGINS`。
- 允许访问：命中白名单时返回对应的 `Origin` 响应头并附带 `Vary: Origin`，合法 `OPTIONS` 预检返回 204；请求没有 `Origin` 头时跳过来源检查，受保护接口仍需验证 API Key。
- 拒绝：来源不在白名单、为空或含多个 `Origin` 头时返回 403（`origin_not_allowed`）。

> [!WARNING]
> Origin 策略只防范浏览器跨源滥用，不能替代 API Key。切勿将无鉴权的 Chromium CDP 端口（默认 9222）暴露到不可信网络。

## 凭证隔离与执行身份

`aiod` 和 `computer-use` 启动子进程时会移除 `AIO_API_KEY`、`SANDBOX_API_KEY` 和 `JWT_PUBLIC_KEY`。命令和代码不会从父进程环境继承这三个变量。

`AIO_DEFAULT_USER` 会影响命令的执行账户和文件的属主，请求中的 `user` 可覆盖执行账户，具体规则如下：

- Unix：以其他 UID 执行命令或原生解释器代码，需由 root 运行 `aiod`。内嵌 Jupyter 内核忽略 `user`。
- Windows：命令请求显式传 `user` 返回 400；设置了 `AIO_DEFAULT_USER` 时，执行请求返回 503。
- 文件：读写始终使用 `aiod` 进程自身权限，`sudo` 与 `AIO_DEFAULT_USER` 只决定新建或覆写对象的属主，见 [文件操作](/zh/daemon/basic/file#文件属主)。

## 相关文档

- [错误处理](/zh/daemon/basic/error-handling)：401、403 与其他状态码
- [可观测性](/zh/daemon/basic/observability)：日志中的凭证脱敏
- [Windows 支持](/zh/daemon/basic/windows)：Windows 上的执行限制
