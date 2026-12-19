"""Fuzz tests for thymus-waf."""

from __future__ import annotations

import io
import json

from thymus_waf import train_and_screen_self_payloads, translate_veteran_schema
from thymus_waf.mcp_server import (
    MAX_STDIN_LINE_BYTES,
    handle_rpc_request,
    run_stdio_server,
)


def test_fuzz_empty_and_malformed_inputs() -> None:
    assert train_and_screen_self_payloads([], [])["screened_count"] == 0
    assert translate_veteran_schema({}, {})["renamed_count"] == 0


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 10) + "\n"
    stdin = io.StringIO(oversized + "{bad json\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB" in lines[0]
    assert "-32700" in lines[1]


def test_fuzz_mcp_unknown_method_and_tool() -> None:
    resp_m = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "nope/method"})
    assert resp_m is not None
    assert resp_m["error"]["code"] == -32601

    resp_t = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "unknown_tool", "arguments": {}},
        }
    )
    assert resp_t is not None
    assert resp_t["result"]["isError"] is True
    assert "error" in json.loads(resp_t["result"]["content"][0]["text"])
