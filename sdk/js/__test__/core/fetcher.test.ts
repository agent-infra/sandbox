import { describe, it, expect, vi } from 'vitest';
import { fetcherImpl, type FetchFunction } from '../../src/core/fetcher/Fetcher.js';

// Mock the getFetchFn function
vi.mock('../../src/core/fetcher/getFetchFn.js', () => ({
  getFetchFn: () => vi.fn().mockResolvedValue(new Response('{}', { status: 200 }))
}));

describe('Fetcher', () => {
  describe('fetcherImpl', () => {
    it('should be a function', () => {
      expect(typeof fetcherImpl).toBe('function');
    });

    it('cancels a pending Retry-After wait without another fetch', async () => {
      vi.useFakeTimers();
      try {
        const controller = new AbortController();
        const fetchFn = vi.fn().mockResolvedValueOnce(
          new Response(null, { status: 429, headers: { 'Retry-After': '60' } })
        );
        const result = fetcherImpl({
          url: 'https://api.example.com/test',
          method: 'GET',
          fetchFn,
          abortSignal: controller.signal,
          maxRetries: 1,
        });

        await vi.advanceTimersByTimeAsync(0);
        expect(vi.getTimerCount()).toBe(1);
        controller.abort();
        expect(vi.getTimerCount()).toBe(0);
        await expect(result).resolves.toMatchObject({
          ok: false,
          error: { reason: 'unknown', errorMessage: 'The user aborted a request' },
        });
        expect(fetchFn).toHaveBeenCalledTimes(1);
      } finally {
        vi.useRealTimers();
      }
    });

    it('retries after Retry-After when the signal stays active', async () => {
      vi.useFakeTimers();
      try {
        const fetchFn = vi.fn()
          .mockResolvedValueOnce(new Response(null, { status: 503, headers: { 'Retry-After': '2' } }))
          .mockResolvedValueOnce(new Response('{"ready":true}'));
        const result = fetcherImpl({
          url: 'https://api.example.com/test',
          method: 'GET',
          fetchFn,
          abortSignal: new AbortController().signal,
        });

        await vi.advanceTimersByTimeAsync(1999);
        expect(fetchFn).toHaveBeenCalledTimes(1);
        await vi.advanceTimersByTimeAsync(1);
        await expect(result).resolves.toMatchObject({ ok: true, body: { ready: true } });
        expect(fetchFn).toHaveBeenCalledTimes(2);
      } finally {
        vi.useRealTimers();
      }
    });

    it('should accept Fetcher.Args and return Promise<APIResponse>', async () => {
      const args = {
        url: 'https://api.example.com/test',
        method: 'GET'
      };

      const result = await fetcherImpl(args);
      expect(result).toBeDefined();
      expect(result.ok).toBeDefined();
    });
  });

  describe('FetchFunction type', () => {
    it('should be defined as a type', () => {
      const fetchFn: FetchFunction = fetcherImpl;
      expect(typeof fetchFn).toBe('function');
    });
  });
});