"""Offline checks for the catalog passed to both evaluation backends."""

import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, call, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# test_max_iterations_fallback may have installed a module-level MCP mock.
# Use real SDK response models here without changing its imports.
with patch.dict(sys.modules):
    if isinstance(sys.modules.get("mcp"), Mock):
        del sys.modules["mcp"]
    from mcp import ClientSession
    from mcp.types import ListToolsResult, Tool

    import main


class TestToolDiscovery(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.session = AsyncMock(spec=ClientSession)
        self.enterContext(patch.object(main, "_mcp_session", self.session))

    async def test_discovers_tools_after_an_empty_page(self) -> None:
        schema = {"type": "object", "properties": {"path": {"type": "string"}}}
        self.session.list_tools.side_effect = [
            ListToolsResult(
                tools=[Tool(name="read", inputSchema={"type": "object"})],
                nextCursor="opaque/1+=%!",
            ),
            ListToolsResult(tools=[], nextCursor="page-two"),
            ListToolsResult(
                tools=[Tool(name="write", description="Save file", inputSchema=schema)]
            ),
        ]

        tools = await main.get_mcp_tools()

        self.assertEqual(
            [tool["function"]["name"] for tool in tools], ["read", "write"]
        )
        self.assertEqual(tools[0]["function"]["description"], "")
        self.assertEqual(
            tools[1],
            {
                "type": "function",
                "function": {
                    "name": "write",
                    "description": "Save file",
                    "parameters": schema,
                },
            },
        )
        self.assertEqual(
            self.session.list_tools.await_args_list,
            [call(), call(cursor="opaque/1+=%!"), call(cursor="page-two")],
        )

    async def test_single_page_needs_one_request(self) -> None:
        self.session.list_tools.return_value = ListToolsResult(tools=[])
        self.assertEqual(await main.get_mcp_tools(), [])
        self.session.list_tools.assert_awaited_once_with()

    async def test_cursor_cycle_aborts_without_a_partial_catalog(self) -> None:
        self.session.list_tools.side_effect = [
            ListToolsResult(
                tools=[Tool(name="read", inputSchema={"type": "object"})],
                nextCursor=cursor,
            )
            for cursor in ("a", "b", "a")
        ]
        with patch.object(main.traceback, "print_exc"):
            self.assertEqual(await main.get_mcp_tools(), [])
        self.assertEqual(self.session.list_tools.await_count, 3)

    async def test_later_error_keeps_discovery_failure_behavior(self) -> None:
        self.session.list_tools.side_effect = [
            ListToolsResult(
                tools=[Tool(name="read", inputSchema={"type": "object"})],
                nextCursor="next",
            ),
            RuntimeError("unavailable"),
        ]
        with patch.object(main.traceback, "print_exc"):
            self.assertEqual(await main.get_mcp_tools(), [])
        self.assertEqual(
            self.session.list_tools.await_args_list, [call(), call(cursor="next")]
        )
