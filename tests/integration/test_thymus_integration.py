"""Integration tests for thymus-waf CLI and MCP server."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from thymus_waf.cli import main as cli_main
from thymus_waf.mcp_server import PROTOCOL_VERSION, TOOLS, handle_rpc_request


def test_cli_all_subcommands(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    scr_file = tmp_path / "screen.json"
    scr_file.write_text(
        json.dumps(
            {
                "self_samples": [{"user": "alice", "count": 5}],
                "candidates": [{"user": "bob", "count": 7}, {"user": "eve", "evil": 1}],
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["screen", str(scr_file)]) == 0
    assert json.loads(capsys.readouterr().out)["non_self_count"] == 1

    assert cli_main(["train-profile", str(scr_file)]) == 0
    assert json.loads(capsys.readouterr().out)["learned_path_count"] == 2

    assert cli_main(["diff-schema", str(scr_file)]) == 0
    assert "evil" in json.loads(capsys.readouterr().out)["unknown_paths"]

    tr_file = tmp_path / "translate.json"
    tr_file.write_text(
        json.dumps(
            {
                "payload": {"usr_id": "u1"},
                "rules": {"renames": {"usr_id": "user_id"}, "defaults": {"v": "2"}},
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["translate", str(tr_file)]) == 0
    assert json.loads(capsys.readouterr().out)["renamed_count"] == 1

    waf_file = tmp_path / "waf.json"
    waf_file.write_text(
        json.dumps(
            {
                "self_samples": [{"user": "alice"}],
                "candidates": [{"user": "bob"}],
                "payload": {"usr_id": "u1"},
                "rules": {"renames": {"usr_id": "user_id"}},
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["waf-audit", str(waf_file)]) == 0
    assert json.loads(capsys.readouterr().out)["screening"]["self_count"] == 1

    mcp_file = tmp_path / "mcp.json"
    mcp_file.write_text(
        json.dumps(
            {"candidates": [{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}]}
        ),
        encoding="utf-8",
    )
    assert cli_main(["screen-mcp", str(mcp_file)]) == 0
    assert json.loads(capsys.readouterr().out)["self_count"] == 1

    assert cli_main(["verify-license"]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True

    assert cli_main(["benchmark", "--iterations", "10"]) == 0
    assert json.loads(capsys.readouterr().out)["ok"] is True


def test_mcp_protocol_and_tools() -> None:
    init = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init is not None
    assert init["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert PROTOCOL_VERSION == "2026-07-28"

    listed = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert listed is not None
    assert len(listed["result"]["tools"]) == 8
    assert len(TOOLS) == 8

    call_res = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "thymus_train_and_screen",
                "arguments": {
                    "self_samples": [{"user": "alice"}],
                    "candidates": [{"user": "bob"}],
                },
            },
        }
    )
    assert call_res is not None
    assert call_res["result"]["isError"] is False
    payload = json.loads(call_res["result"]["content"][0]["text"])
    assert payload["self_count"] == 1
