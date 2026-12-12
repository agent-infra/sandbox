import { describe, expect, expectTypeOf, it, vi } from 'vitest';
import { type SandboxApi, SandboxClient } from '../src/index.js';

const environment = 'http://sandbox.test';
const request = { id: 'session' };
const headers = { Accept: 'text/event-stream' };

describe('shell.view', () => {
  it('reads SSE output before EOF and continues on the same stream', async () => {
    const first = new TextEncoder().encode('data: first\n\n');
    const second = new TextEncoder().encode('data: second\n\n');
    let source!: ReadableStreamDefaultController<Uint8Array>;
    const body = new ReadableStream<Uint8Array>({
      start(controller) {
        source = controller;
        controller.enqueue(first);
      },
    });
    const response = new Response(body, {
      headers: { 'Content-Type': 'text/event-stream; charset=utf-8' },
    });
    const client = new SandboxClient({
      environment,
      fetch: async () => response,
    });

    const result = await client.shell.view(request, { headers });
    if (!result.ok || !result.body.stream) {
      throw new Error('Expected a shell event stream');
    }

    const reader = result.body.stream.getReader();
    expect(await reader.read()).toEqual({ done: false, value: first });
    source.enqueue(second);
    expect(await reader.read()).toEqual({ done: false, value: second });
    source.close();
    expect((await reader.read()).done).toBe(true);
  }, 2000);

  it('forwards the Accept header and lets the caller cancel the stream', async () => {
    const cancel = vi.fn();
    const body = new ReadableStream<Uint8Array>({
      start(controller) {
        controller.enqueue(new TextEncoder().encode(': ready\n\n'));
        controller.close();
      },
      cancel,
    });
    const client = new SandboxClient({
      environment,
      headers: { accept: 'application/json' },
      fetch: async (_, init) => {
        expect(new Headers(init?.headers).get('accept')).toBe(headers.Accept);
        return new Response(body, {
          headers: { 'Content-Type': 'Text/Event-Stream' },
        });
      },
    });

    const { data, rawResponse } = await client.shell
      .view(request, { headers })
      .withRawResponse();
    expect(rawResponse.status).toBe(200);
    if (!data.ok || !data.body.stream) {
      throw new Error('Expected a shell event stream');
    }
    await data.body.stream.cancel('done');
    expect(cancel).toHaveBeenCalledWith('done');
  });

  it.each([
    ['by default', undefined],
    ['when the server declines SSE', { headers }],
  ] as const)('returns a JSON snapshot %s', async (_, options) => {
    const snapshot = {
      success: true,
      data: { session_id: request.id, output: 'hello', status: 'running' },
    };
    const client = new SandboxClient({
      environment,
      fetch: async () => Response.json(snapshot),
    });

    const result = await client.shell.view(request, options);
    if (!result.ok) throw new Error('Expected a shell snapshot');
    expectTypeOf(
      result.body,
    ).toMatchTypeOf<SandboxApi.ResponseShellViewResult>();
    expect(result.body.data?.output).toBe('hello');
    expect(result.body).toEqual(snapshot);
  });

  it('keeps the typed 422 error when requesting SSE', async () => {
    const validation = {
      detail: [{ loc: ['body', 'id'], msg: 'Invalid id', type: 'value_error' }],
    };
    const client = new SandboxClient({
      environment,
      fetch: async () => Response.json(validation, { status: 422 }),
    });

    const result = await client.shell.view(request, { headers });
    expect(result).toMatchObject({
      ok: false,
      error: { statusCode: 422, content: validation },
      rawResponse: { status: 422 },
    });
  });
});
