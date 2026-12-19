import asyncio
import io

import httpx
import pytest

from agent_sandbox import AsyncSandbox, Sandbox
from agent_sandbox.core.api_error import ApiError


@pytest.fixture(params=["sync", "async"])
def invoke(request):
    """Run the same public SDK call through both HTTP clients."""

    def run(handler, call):
        transport = httpx.MockTransport(handler)
        if request.param == "sync":
            with httpx.Client(transport=transport) as client:
                return call(Sandbox(base_url="https://sandbox.test", httpx_client=client))

        async def run_async():
            async with httpx.AsyncClient(transport=transport) as client:
                return await call(AsyncSandbox(base_url="https://sandbox.test", httpx_client=client))

        return asyncio.run(run_async())

    return run


@pytest.mark.parametrize(
    "options,status,attempts",
    [(None, 503, 1), ({"max_retries": 0}, 503, 1), ({"max_retries": 2}, 429, 3), ({"max_retries": 2}, 400, 1)],
)
def test_retry_budget(invoke, options, status, attempts):
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(status, headers={"Retry-After": "0"}, json={"success": False})

    with pytest.raises(ApiError) as error:
        invoke(handler, lambda sdk: sdk.sandbox.get_python_packages(request_options=options))
    assert error.value.status_code == status
    assert len(requests) == attempts


@pytest.mark.parametrize("budget", [1, 3])
def test_upload_retries_keep_destination_and_stop_on_success(invoke, budget):
    bodies = []

    def handler(request):
        bodies.append(request.content)
        if len(bodies) == 1:
            return httpx.Response(503, headers={"Retry-After": "0"}, json={"success": False})
        return httpx.Response(200, json={"success": True})

    result = invoke(
        handler,
        lambda sdk: sdk.file.upload_file(
            file=("report.txt", io.BytesIO(b"report contents")),
            path="/tmp/report.txt",
            request_options={"max_retries": budget},
        ),
    )
    assert result.success
    assert len(bodies) == 2
    for body in bodies:
        assert b'name="path"\r\n\r\n/tmp/report.txt\r\n' in body
        assert b"report contents" in body


def test_do_not_resend_consumed_upload(invoke):
    class OneShotFile(io.BytesIO):
        def seekable(self):
            return False

        def seek(self, *args):
            raise io.UnsupportedOperation("not seekable")

    bodies = []

    def handler(request):
        bodies.append(request.content)
        return httpx.Response(503, headers={"Retry-After": "0"}, json={"success": False})

    with pytest.raises(ApiError) as error:
        invoke(
            handler,
            lambda sdk: sdk.file.upload_file(file=OneShotFile(b"only once"), request_options={"max_retries": 3}),
        )
    assert error.value.status_code == 503
    assert len(bodies) == 1
