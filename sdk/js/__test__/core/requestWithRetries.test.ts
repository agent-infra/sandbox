import { afterEach, describe, expect, it, vi } from 'vitest';
import { requestWithRetries } from '../../src/core/fetcher/requestWithRetries.js';

describe('requestWithRetries', () => {
  afterEach(() => {
    vi.useRealTimers();
    vi.restoreAllMocks();
  });

  it.each([
    ['0', 0],
    ['00', 0],
    ['2', 2000],
    ['100', 60000],
    ['Thu, 01 Jan 2026 00:00:03 GMT', 3000],
    ['0ms', 1000],
  ] as const)('handles Retry-After: %s', async (value, delay) => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-01-01T00:00:00Z'));
    vi.spyOn(Math, 'random').mockReturnValue(0.5);
    const request = vi.fn()
      .mockResolvedValueOnce(new Response(null, { status: 429, headers: { 'Retry-After': value } }))
      .mockResolvedValueOnce(new Response(null, { status: 200 }));

    const start = Date.now();
    const pending = requestWithRetries(request, 1);
    await vi.runAllTimersAsync();

    expect((await pending).status).toBe(200);
    expect(request).toHaveBeenCalledTimes(2);
    expect(Date.now() - start).toBe(delay);
  });
});
