# 可观测性

`aiod` 将请求日志写入标准输出，通过 `/metrics` 提供 Prometheus 指标。配置 OTLP 端点后，还可以按请求查看 OpenTelemetry 追踪。

## 日志

每个请求产生一条 JSON 日志。用 `logid` 查找请求，再查看 `HTTP_REQUEST` 消息中的字段。

| 字段 | 含义 |
| :-- | :-- |
| `method`、`path`、`route` | HTTP 方法、请求路径和匹配的路由模板 |
| `status`、`duration_ms` | HTTP 状态码和耗时（毫秒） |
| `logid`、`client_ip` | 请求 ID 和客户端地址 |
| `success`、`error_kind`、`error_message` | 请求结果、错误类型和错误消息 |
| `query`、`request`、`response` | 脱敏后的查询参数、请求体摘要、响应类型和长度 |
| `trace_id`、`span_id` | 启用追踪时用于关联请求 |

查询参数和 JSON 中的敏感字段会记录原值长度和短 SHA-256 摘要。例如，键名含 `token`、`password` 或 `api_key` 就会匹配。JSON 请求体还会对 `command`、`code`、`content`、`env` 和 `input` 等键脱敏。

`request.params.command` 记录脱敏标记、原长度和摘要。以下仅展示相关字段（以命令 `pwd` 为例）。

```json
{
  "request": {
    "captured": true,
    "params": {
      "command": {"redacted": true, "len": 3, "sha256": "a1159e9df367"}
    }
  }
}
```

仅采集带 `Content-Length` 且大小在 1 字节到 8 KiB 之间的 `application/json` 请求体。上传、流式请求、WebSocket 握手和超限请求体会记录 `captured: false` 和 `reason`。

请求 ID 依次取自 `x-tt-logid`、`x-logid`、`x-log-id` 或 `x-request-id`。均缺失时由 `aiod` 生成。响应通过 `x-tt-logid` 返回该 ID，调用 `computer-use` 时也会转发。

`AIO_RUST_LOG_LEVEL` 默认为 `info`，支持 `aio_daemon=debug,info` 等过滤表达式。

## 指标

`GET /metrics` 返回 Prometheus 文本指标。已配置 API key 时，请在请求中携带密钥。

```bash
curl "$BASE_URL/metrics" -H "Authorization: Bearer $AIO_API_KEY"
```

| 指标 | 类型 | 标签 |
| :-- | :-- | :-- |
| `http_requests_total` | Counter | `method`、`route`、`status` |
| `http_request_duration_seconds` | Histogram | 无，统计整个进程的请求耗时 |
| `command_exec_total` | Counter | 无 |
| `command_exec_duration_seconds` | Histogram | 无 |

两个直方图的分桶边界从 1 毫秒到 30 秒。未匹配的路由使用 `<unmatched>` 标签。

## 追踪

追踪默认关闭。启动 `aiod` 时，将 `OTEL_EXPORTER_OTLP_ENDPOINT` 设为当前部署中可达的 HTTP 接收地址即可启用（示例中的 `collector` 请替换为实际主机名）。

```bash
OTEL_EXPORTER_OTLP_ENDPOINT=http://collector:4317 aiod start
```

| 环境变量 | 默认值 | 用途 |
| :-- | :-- | :-- |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | 未设置 | 上报追踪的接收端地址 |
| `OTEL_EXPORTER_OTLP_PROTOCOL` | `grpc` | 可选 `grpc` 或 `http/protobuf` |
| `OTEL_EXPORTER_OTLP_HEADERS` | 未设置 | 接收端鉴权请求头 |
| `OTEL_EXPORTER_OTLP_TIMEOUT` | `10000` | 上报超时（毫秒） |
| `OTEL_SERVICE_NAME` | `aiod`，桌面服务为 `computer-use` | 追踪中显示的服务名 |
| `OTEL_RESOURCE_ATTRIBUTES` | 未设置 | 附加资源属性 |
| `OTEL_SDK_DISABLED` | 未设置 | 设为 `true` 可关闭上报 |

每个请求生成一个 `server` span。调用 `computer-use` 时，`aiod` 会转发追踪上下文。在 Jaeger 中打开一次桌面请求的 trace，展开 `aiod` 的 span，即可查看调用 `computer-use` 时产生的子 span。

专用于追踪的 `_TRACES_` 变量优先。使用 `http/protobuf` 时，通用端点会追加 `/v1/traces`，`OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` 则使用完整地址。

> [!NOTE]
> `aiod` 的 OTLP 导出器支持明文 `http://` 连接。

## 相关文档

[鉴权](/zh/daemon/basic/authentication) · [错误处理](/zh/daemon/basic/error-handling)
