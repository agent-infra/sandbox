# Observability

`aiod` writes request logs to stdout and serves Prometheus metrics at `/metrics`. Configure an OTLP endpoint to view OpenTelemetry traces for individual requests.

## Logs

Each request produces one JSON log line. Find the request by `logid`, then inspect the fields in its `HTTP_REQUEST` message.

| Fields | Meaning |
| :-- | :-- |
| `method`, `path`, `route` | HTTP method, request path, and matched route template |
| `status`, `duration_ms` | HTTP status and duration in milliseconds |
| `logid`, `client_ip` | Request ID and client address |
| `success`, `error_kind`, `error_message` | Outcome, error type, and error message |
| `query`, `request`, `response` | Redacted query parameters, request body summary, and response type and length |
| `trace_id`, `span_id` | Identify the request in a trace when tracing is enabled |

Sensitive query parameters and JSON fields are logged with their original length and a short SHA-256 digest. Matching names include those containing `token`, `password`, or `api_key`. In JSON bodies, payload keys such as `command`, `code`, `content`, `env`, and `input` are also redacted.

`request.params.command` contains a redaction flag, the original length, and a digest. This excerpt shows those fields for the command `pwd`.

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

Body capture requires `application/json` and a `Content-Length` from 1 byte to 8 KiB. Uploads, streams, WebSocket handshakes, and oversized bodies log `captured: false` with a `reason`.

The request ID comes from `x-tt-logid`, `x-logid`, `x-log-id`, or `x-request-id`, in that order. If all are absent, `aiod` generates one. It returns the ID in `x-tt-logid` and forwards it to `computer-use`.

`AIO_RUST_LOG_LEVEL` defaults to `info` and accepts filters such as `aio_daemon=debug,info`.

## Metrics

`GET /metrics` serves metrics in Prometheus text format. Include the API key if one is configured.

```bash
curl "$BASE_URL/metrics" -H "Authorization: Bearer $AIO_API_KEY"
```

| Metric | Type | Labels |
| :-- | :-- | :-- |
| `http_requests_total` | Counter | `method`, `route`, `status` |
| `http_request_duration_seconds` | Histogram | None. Tracks request duration across the process |
| `command_exec_total` | Counter | None |
| `command_exec_duration_seconds` | Histogram | None |

Both histograms use bucket boundaries from 1 ms to 30 s. Unmatched routes use the `<unmatched>` label.

## Tracing

Tracing is off by default. Set `OTEL_EXPORTER_OTLP_ENDPOINT` to an HTTP collector endpoint reachable from your deployment when starting `aiod` (replace `collector` with your collector host).

```bash
OTEL_EXPORTER_OTLP_ENDPOINT=http://collector:4317 aiod start
```

| Environment variable | Default | Use |
| :-- | :-- | :-- |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Unset | Trace collector endpoint |
| `OTEL_EXPORTER_OTLP_PROTOCOL` | `grpc` | Accepts `grpc` or `http/protobuf` |
| `OTEL_EXPORTER_OTLP_HEADERS` | Unset | Collector authentication headers |
| `OTEL_EXPORTER_OTLP_TIMEOUT` | `10000` | Export timeout in milliseconds |
| `OTEL_SERVICE_NAME` | `aiod`, or `computer-use` for the desktop worker | Service name shown in traces |
| `OTEL_RESOURCE_ATTRIBUTES` | Unset | Additional resource attributes |
| `OTEL_SDK_DISABLED` | Unset | Set to `true` to disable export |

Each request creates a `server` span. `aiod` forwards the trace context to `computer-use`. Open a desktop request trace in Jaeger and expand the `aiod` span to see the child span for its call to `computer-use`.

Trace-specific `_TRACES_` variables take precedence. With `http/protobuf`, the generic endpoint gains a `/v1/traces` suffix. `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` is used as supplied.

> [!NOTE]
> The OTLP exporter in `aiod` supports plaintext `http://` connections.

## Related documentation

[Authentication](/daemon/basic/authentication) · [Error Handling](/daemon/basic/error-handling)
