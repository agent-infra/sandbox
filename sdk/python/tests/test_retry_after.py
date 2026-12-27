import unittest

import httpx

from agent_sandbox.core.http_client import _retry_timeout


class RetryAfterTest(unittest.TestCase):
    def test_millisecond_header_takes_precedence_over_seconds(self):
        for value, expected in [("1250", 1.25), ("25.5", 0.0255)]:
            with self.subTest(value=value):
                headers = {"Retry-After-Ms": value, "Retry-After": "5"}
                response = httpx.Response(429, headers=headers)
                self.assertEqual(_retry_timeout(response, retries=0), expected)

    def test_invalid_milliseconds_fall_back_to_seconds(self):
        for value in ("invalid", "0", "-1", "nan", "inf"):
            with self.subTest(value=value):
                headers = {"Retry-After-Ms": value, "Retry-After": "5"}
                response = httpx.Response(429, headers=headers)
                self.assertEqual(_retry_timeout(response, retries=0), 5)
