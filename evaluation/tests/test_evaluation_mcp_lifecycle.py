"""Offline regression tests for evaluation MCP resource ownership."""

import asyncio
from contextlib import asynccontextmanager
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import AsyncMock, patch

import anyio
from mcp import ClientSession
from mcp.server import Server

EVALUATION_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVALUATION_DIR))
spec = importlib.util.spec_from_file_location(
    "evaluation_session_tests", EVALUATION_DIR / "main.py"
)
evaluation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluation)


class TestMCPSessionLifecycle(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.events = []
        self.session_class = ClientSession
        events = self.events

        class RecordingSession(ClientSession):
            async def __aenter__(self):
                events.append("session_enter")
                return await super().__aenter__()

            async def __aexit__(self, *args):
                try:
                    return await super().__aexit__(*args)
                finally:
                    events.append("session_exit")

        self.recording_session = RecordingSession

    @asynccontextmanager
    async def transport(self, _url, *, serve=False):
        self.events.append("transport_enter")
        incoming_send, incoming_receive = anyio.create_memory_object_stream(10)
        outgoing_send, outgoing_receive = anyio.create_memory_object_stream(10)
        async with anyio.create_task_group() as group:
            if serve:
                server = Server("lifecycle-test")

                @server.list_tools()
                async def tools():
                    return []

                group.start_soon(
                    server.run,
                    outgoing_receive,
                    incoming_send,
                    server.create_initialization_options(),
                )
            try:
                yield incoming_receive, outgoing_send, lambda: None
            finally:
                self.events.append("transport_exit")
                group.cancel_scope.cancel()
                for stream in (
                    incoming_send, incoming_receive, outgoing_send, outgoing_receive
                ):
                    stream.close()

    def resources(self, initialize=None):
        """Patch connection boundaries while retaining real MCP task groups."""
        from contextlib import ExitStack

        stack = ExitStack()
        stack.enter_context(patch.object(evaluation, "streamablehttp_client", self.transport))
        stack.enter_context(patch.object(evaluation, "ClientSession", self.recording_session))
        if initialize is not None:
            stack.enter_context(patch.object(self.recording_session, "initialize", initialize))
        return stack

    async def test_handshake_failure_rolls_back_resources(self):
        initialize = AsyncMock(side_effect=TimeoutError("handshake failed"))
        with self.resources(initialize):
            try:
                result = await evaluation.init_global_mcp_session("https://sandbox.invalid/mcp")
                self.assertIsNone(result)
                self.assertIsNone(evaluation._mcp_session)
                self.assertEqual(self.events, [
                    "transport_enter", "session_enter", "session_exit", "transport_exit"
                ])
            finally:
                await evaluation.cleanup_global_mcp_session()

    async def test_failed_handshake_can_retry_and_reuse_success(self):
        initialize = AsyncMock(side_effect=[TimeoutError("handshake failed"), None])
        with self.resources(initialize):
            try:
                first = await evaluation.init_global_mcp_session("https://sandbox.invalid/mcp")
                self.assertIsNone(first)
                session = await evaluation.init_global_mcp_session("https://sandbox.invalid/mcp")
                self.assertIsInstance(session, self.recording_session)
                reused = await evaluation.init_global_mcp_session("https://sandbox.invalid/mcp")
                self.assertIs(reused, session)
                self.assertEqual(initialize.await_count, 2)
                self.assertEqual(self.events.count("transport_enter"), 2)
            finally:
                await evaluation.cleanup_global_mcp_session()
            self.assertEqual(self.events.count("session_exit"), 2)
            self.assertEqual(self.events.count("transport_exit"), 2)

    async def test_session_entry_failure_closes_only_transport(self):
        with self.resources(), patch.object(
            self.recording_session, "__aenter__", AsyncMock(side_effect=RuntimeError("entry failed"))
        ):
            try:
                result = await evaluation.init_global_mcp_session("https://sandbox.invalid/mcp")
                self.assertIsNone(result)
                self.assertIsNone(evaluation._mcp_session)
                self.assertEqual(self.events, ["transport_enter", "transport_exit"])
            finally:
                await evaluation.cleanup_global_mcp_session()

    async def test_transport_entry_failure_does_not_enter_session(self):
        @asynccontextmanager
        async def failing_transport(_url):
            raise ConnectionError("transport failed")
            yield

        with self.resources(), patch.object(
            evaluation, "streamablehttp_client", failing_transport
        ):
            try:
                result = await evaluation.init_global_mcp_session("https://sandbox.invalid/mcp")
                self.assertIsNone(result)
                self.assertIsNone(evaluation._mcp_session)
                self.assertEqual(self.events, [])
            finally:
                await evaluation.cleanup_global_mcp_session()

    async def test_cancelled_handshake_unwinds_in_owning_task(self):
        entered = asyncio.Event()

        async def initialize():
            entered.set()
            await asyncio.Event().wait()

        async def connect():
            try:
                await evaluation.init_global_mcp_session("https://sandbox.invalid/mcp")
            except asyncio.CancelledError:
                self.assertIsNone(evaluation._mcp_session)
                self.assertEqual(self.events[-2:], ["session_exit", "transport_exit"])
                raise
            finally:
                # The baseline also needs cleanup in the task that entered its scopes.
                await evaluation.cleanup_global_mcp_session()

        with self.resources(AsyncMock(side_effect=initialize)):
            task = asyncio.create_task(connect())
            await asyncio.wait_for(entered.wait(), timeout=5)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
        self.assertIsNone(evaluation._mcp_session)
        self.assertEqual(self.events, [
            "transport_enter", "session_enter", "session_exit", "transport_exit"
        ])

    async def test_real_handshake_and_idempotent_cleanup(self):
        @asynccontextmanager
        async def serving_transport(url):
            async with self.transport(url, serve=True) as streams:
                yield streams

        with self.resources(), patch.object(
            evaluation, "streamablehttp_client", serving_transport
        ):
            try:
                session = await evaluation.init_global_mcp_session("https://sandbox.invalid/mcp")
                self.assertIsInstance(session, self.recording_session)
                self.assertEqual((await session.list_tools()).tools, [])
            finally:
                await evaluation.cleanup_global_mcp_session()
            await evaluation.cleanup_global_mcp_session()
        self.assertIsNone(evaluation._mcp_session)
        self.assertEqual(self.events.count("session_exit"), 1)
        self.assertEqual(self.events.count("transport_exit"), 1)

    async def test_agent_setup_failure_releases_session(self):
        with self.resources(AsyncMock()), patch.object(
            evaluation, "AzureOpenAIAgentLoop", side_effect=ValueError("bad agent configuration")
        ), patch.object(evaluation, "XMLDatasetParser") as parser, patch.object(
            evaluation, "get_mcp_tools", AsyncMock(return_value=[])
        ), patch.object(evaluation, "upload_test_files_to_sandbox", AsyncMock()):
            parser.return_value.parse.return_value = []
            try:
                with self.assertRaisesRegex(ValueError, "bad agent configuration"):
                    await evaluation.run_evaluation("unused.xml", "https://sandbox.invalid/mcp")
                self.assertIsNone(evaluation._mcp_session)
                self.assertEqual(self.events[-2:], ["session_exit", "transport_exit"])
            finally:
                await evaluation.cleanup_global_mcp_session()

    async def test_failed_connection_stops_before_agent_setup(self):
        with self.resources(AsyncMock(side_effect=TimeoutError("handshake failed"))), patch.object(
            evaluation, "AzureOpenAIAgentLoop"
        ) as agent, patch.object(evaluation, "XMLDatasetParser") as parser, patch.object(
            evaluation, "get_mcp_tools", AsyncMock(return_value=[])
        ), patch.object(evaluation, "upload_test_files_to_sandbox", AsyncMock()):
            parser.return_value.parse.return_value = []
            try:
                with self.assertRaisesRegex(RuntimeError, "Failed to initialize MCP session"):
                    await evaluation.run_evaluation("unused.xml", "https://sandbox.invalid/mcp")
                agent.assert_not_called()
                self.assertIsNone(evaluation._mcp_session)
            finally:
                await evaluation.cleanup_global_mcp_session()

    async def test_successful_evaluation_returns_report_and_closes_session(self):
        agent = type("Agent", (), {"run": AsyncMock(return_value=(
            "<summary>done</summary><feedback>ok</feedback><response>42</response>", {}
        ))})()
        with self.resources(AsyncMock()), patch.object(
            evaluation, "AzureOpenAIAgentLoop", return_value=agent
        ), patch.object(evaluation, "XMLDatasetParser") as parser, patch.object(
            evaluation, "get_mcp_tools", AsyncMock(return_value=[])
        ), patch.object(evaluation, "upload_test_files_to_sandbox", AsyncMock()):
            parser.return_value.parse.return_value = [{"prompt": "answer", "response": "42"}]
            try:
                report = await evaluation.run_evaluation("unused.xml", "https://sandbox.invalid/mcp")
                self.assertIn("1/1 (100.0%)", report)
                self.assertIsNone(evaluation._mcp_session)
                self.assertEqual(self.events[-2:], ["session_exit", "transport_exit"])
            finally:
                await evaluation.cleanup_global_mcp_session()

    async def test_cancelled_evaluation_closes_connected_session(self):
        running = asyncio.Event()

        async def run(*_args):
            running.set()
            await asyncio.Event().wait()

        agent = type("Agent", (), {"run": AsyncMock(side_effect=run)})()

        async def evaluate():
            try:
                await evaluation.run_evaluation("unused.xml", "https://sandbox.invalid/mcp")
            except asyncio.CancelledError:
                self.assertIsNone(evaluation._mcp_session)
                self.assertEqual(self.events[-2:], ["session_exit", "transport_exit"])
                raise
            finally:
                await evaluation.cleanup_global_mcp_session()

        with self.resources(AsyncMock()), patch.object(
            evaluation, "AzureOpenAIAgentLoop", return_value=agent
        ), patch.object(evaluation, "XMLDatasetParser") as parser, patch.object(
            evaluation, "get_mcp_tools", AsyncMock(return_value=[])
        ), patch.object(evaluation, "upload_test_files_to_sandbox", AsyncMock()):
            parser.return_value.parse.return_value = [{"prompt": "answer", "response": "42"}]
            task = asyncio.create_task(evaluate())
            await asyncio.wait_for(running.wait(), timeout=5)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
        self.assertEqual(self.events.count("session_exit"), 1)
        self.assertEqual(self.events.count("transport_exit"), 1)


if __name__ == "__main__":
    unittest.main()
