import { afterEach, describe, expect, it, vi } from 'vitest';

import { request } from '../../src/providers/sign';
import { VolcengineProvider } from '../../src/providers/volcengine';

function signedRequest() {
  return request(
    'POST',
    new Date('2026-01-01T00:00:00Z'),
    {},
    {},
    'test-access-key',
    'test-secret-key',
    null,
    'CreateSandbox',
    '{"FunctionId":"func-123"}',
  );
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('Volcengine signed request HTTP errors', () => {
  it.each([
    [401, 'Unauthorized'],
    [403, 'Forbidden'],
    [429, 'Too Many Requests'],
    [500, 'Internal Server Error'],
  ])(
    'rejects HTTP %i even when the body is valid JSON',
    async (status, statusText) => {
      vi.stubGlobal(
        'fetch',
        vi.fn().mockResolvedValue(
          new Response(
            JSON.stringify({
              ResponseMetadata: { Error: { Message: 'Request failed' } },
            }),
            {
              status,
              statusText,
              headers: { 'Content-Type': 'application/json' },
            },
          ),
        ),
      );

      const result = signedRequest();
      await expect(result).rejects.toThrow(
        `Volcengine CreateSandbox request failed: HTTP ${status} ${statusText}`,
      );
      await expect(result).rejects.toThrow('"Message":"Request failed"');
    },
  );

  it.each(['<html>Bad Gateway</html>', ''])(
    'reports the HTTP error before attempting to parse a non-JSON body',
    async (body) => {
      vi.stubGlobal(
        'fetch',
        vi
          .fn()
          .mockResolvedValue(
            new Response(body, { status: 502, statusText: 'Bad Gateway' }),
          ),
      );

      await expect(signedRequest()).rejects.toThrow(
        'Volcengine CreateSandbox request failed: HTTP 502 Bad Gateway',
      );
    },
  );

  it('includes the status code when the response has no status text', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response('{}', { status: 503 })),
    );

    await expect(signedRequest()).rejects.toThrow(
      'Volcengine CreateSandbox request failed: HTTP 503',
    );
  });

  it('returns successful JSON responses unchanged', async () => {
    const payload = { Result: { SandboxId: 'sb-123' } };
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValue(
          new Response(JSON.stringify(payload), { status: 200 }),
        ),
    );

    await expect(signedRequest()).resolves.toEqual(payload);
  });

  it('preserves network failures', async () => {
    const error = new TypeError('fetch failed');
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(error));

    await expect(signedRequest()).rejects.toBe(error);
  });
});

describe('VolcengineProvider HTTP error propagation', () => {
  it.each([
    [
      'CreateSandbox',
      (provider: VolcengineProvider) => provider.createSandbox('func-123'),
    ],
    [
      'KillSandbox',
      (provider: VolcengineProvider) =>
        provider.deleteSandbox('func-123', 'sb-123'),
    ],
    [
      'DescribeSandbox',
      (provider: VolcengineProvider) =>
        provider.getSandbox('func-123', 'sb-123'),
    ],
    [
      'SetSandboxTimeout',
      (provider: VolcengineProvider) =>
        provider.setSandboxTimeout('func-123', 'sb-123', 120),
    ],
    [
      'ListSandboxes',
      (provider: VolcengineProvider) => provider.listSandboxes('func-123'),
    ],
  ])(
    '%s rejects an HTTP failure through the real signing layer',
    async (action, invoke) => {
      vi.stubGlobal(
        'fetch',
        vi
          .fn()
          .mockResolvedValue(
            new Response('{}', { status: 403, statusText: 'Forbidden' }),
          ),
      );
      const provider = new VolcengineProvider({
        accessKey: 'test-access-key',
        secretKey: 'test-secret-key',
      });

      await expect(invoke(provider)).rejects.toThrow(
        `Volcengine ${action} request failed: HTTP 403 Forbidden`,
      );
    },
  );

  it.each(['ListTriggers', 'ListRoutes'])(
    '%s rejects an HTTP failure during APIG domain lookup',
    async (action) => {
      const fetch = vi.fn();
      if (action === 'ListRoutes') {
        fetch.mockResolvedValueOnce(
          new Response(
            JSON.stringify({
              Result: {
                Items: [
                  {
                    Type: 'apig',
                    DetailedConfig: '{"UpstreamId":"upstream-123"}',
                  },
                ],
              },
            }),
            { status: 200 },
          ),
        );
      }
      fetch.mockResolvedValueOnce(
        new Response('{}', { status: 403, statusText: 'Forbidden' }),
      );
      vi.stubGlobal('fetch', fetch);
      const provider = new VolcengineProvider({
        accessKey: 'test-access-key',
        secretKey: 'test-secret-key',
      });

      await expect(provider.getApigDomains('func-123')).rejects.toThrow(
        `Volcengine ${action} request failed: HTTP 403 Forbidden`,
      );
    },
  );
});
