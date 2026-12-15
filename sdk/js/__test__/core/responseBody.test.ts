import { describe, expect, it } from 'vitest';
import { SandboxClient } from '../../src/Client.js';
import { fetcherImpl } from '../../src/core/fetcher/Fetcher.js';

const url = 'https://example.invalid/v1/sandbox';

describe('JSON response parsing', () => {
  it('reports an HTML page as a failure through the public client', async () => {
    const rawBody = '<html>Sign in</html>';
    const client = new SandboxClient({
      environment: 'https://example.invalid',
      fetch: async () =>
        new Response(rawBody, { headers: { 'Content-Type': 'text/html' } }),
    });

    const result = await client.sandbox.getContext();

    expect(result).toMatchObject({
      ok: false,
      error: { content: { reason: 'non-json', statusCode: 200, rawBody } },
    });
    expect(result.rawResponse.status).toBe(200);
    expect(result.rawResponse.headers.get('content-type')).toBe('text/html');
  });

  it('preserves the status and raw text of truncated JSON', async () => {
    const rawBody = '{"data":';
    const result = await fetcherImpl({
      url,
      method: 'GET',
      responseType: 'json',
      fetchFn: async () =>
        new Response(rawBody, {
          status: 201,
          headers: { 'Content-Type': 'application/json' },
        }),
    });

    expect(result).toMatchObject({
      ok: false,
      error: { reason: 'non-json', statusCode: 201, rawBody },
      rawResponse: { status: 201 },
    });
  });

  it('keeps valid JSON even if it looks like a parse failure', async () => {
    const body = {
      ok: false,
      error: { reason: 'non-json', statusCode: 200, rawBody: 'example' },
    };
    const result = await fetcherImpl({
      url,
      method: 'GET',
      fetchFn: async () => new Response(JSON.stringify(body)),
    });

    expect(result).toMatchObject({ ok: true, body });
  });

  it('keeps empty responses successful', async () => {
    const result = await fetcherImpl({
      url,
      method: 'GET',
      fetchFn: async () => new Response(null, { status: 204 }),
    });

    expect(result).toMatchObject({ ok: true, body: undefined });
  });

  it('returns plain text unchanged when requested', async () => {
    const result = await fetcherImpl({
      url,
      method: 'GET',
      responseType: 'text',
      fetchFn: async () => new Response('plain text'),
    });

    expect(result).toMatchObject({ ok: true, body: 'plain text' });
  });

  it('preserves HTTP errors without a content type', async () => {
    const body = { message: 'missing' };
    const result = await fetcherImpl({
      url,
      method: 'GET',
      fetchFn: async () =>
        new Response(new TextEncoder().encode(JSON.stringify(body)), {
          status: 404,
        }),
    });

    expect(result).toMatchObject({
      ok: false,
      error: { reason: 'status-code', statusCode: 404, body },
    });
  });
});
