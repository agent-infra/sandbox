import { fromJson } from "../json.js";
import { getBinaryResponse } from "./BinaryResponse.js";
import type { Fetcher } from "./Fetcher.js";
import { isResponseWithBody } from "./ResponseWithBody.js";

type ResponseBody = { ok: true; body: unknown } | { ok: false; error: Fetcher.NonJsonError };

export async function getResponseBody(response: Response, responseType?: string): Promise<ResponseBody> {
    if (!isResponseWithBody(response)) {
        return { ok: true, body: undefined };
    }
    switch (responseType) {
        case "binary-response":
            return { ok: true, body: getBinaryResponse(response) };
        case "blob":
            return { ok: true, body: await response.blob() };
        case "arrayBuffer":
            return { ok: true, body: await response.arrayBuffer() };
        case "sse":
        case "streaming":
            return { ok: true, body: response.body };
        case "text":
            return { ok: true, body: await response.text() };
    }

    // Keep the parse result separate from any ok/error fields in the JSON payload.
    const text = await response.text();
    try {
        return { ok: true, body: text.length > 0 ? fromJson(text) : undefined };
    } catch {
        return {
            ok: false,
            error: { reason: "non-json", statusCode: response.status, rawBody: text },
        };
    }
}
