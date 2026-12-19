"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for thymus-waf."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import (
    diff_schema,
    screen_mcp_payloads,
    train_and_screen_self_payloads,
    train_profile,
    translate_veteran_schema,
    waf_audit,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends

SERVER_NAME = "thymus-waf-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "thymus_train_and_screen",
        "description": "Learn structural Self JSON profiles and reject Non-Self anomalies.",
        "inputSchema": {
            "type": "object",
            "required": ["self_samples", "candidates"],
            "properties": {"self_samples": {"type": "array"}, "candidates": {"type": "array"}},
        },
    },
    {
        "name": "thymus_translate_schema",
        "description": "Bidirectional legacy-to-modern API payload adapter with deprecation telemetry.",
        "inputSchema": {
            "type": "object",
            "required": ["payload", "rules"],
            "properties": {
                "payload": {"type": "object"},
                "rules": {"type": "object"},
                "direction": {"type": "string"},
            },
        },
    },
    {
        "name": "thymus_waf_audit",
        "description": "Run combined Self/Non-Self screening and schema translation audit.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "self_samples": {"type": "array"},
                "candidates": {"type": "array"},
                "payload": {"type": "object"},
                "rules": {"type": "object"},
            },
        },
    },
    {
        "name": "thymus_screen_mcp_payload",
        "description": "Screen JSON-RPC/MCP payloads against baseline MCP Self profile.",
        "inputSchema": {
            "type": "object",
            "required": ["candidates"],
            "properties": {"candidates": {"type": "array"}},
        },
    },
    {
        "name": "thymus_train_profile",
        "description": "Train a Self profile and return learned topology counts.",
        "inputSchema": {
            "type": "object",
            "required": ["self_samples"],
            "properties": {"self_samples": {"type": "array"}},
        },
    },
    {
        "name": "thymus_diff_schema",
        "description": "Extract unknown topology keys from candidate payloads relative to Self samples.",
        "inputSchema": {
            "type": "object",
            "required": ["self_samples", "candidates"],
            "properties": {"self_samples": {"type": "array"}, "candidates": {"type": "array"}},
        },
    },
    {
        "name": "thymus_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "thymus_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "thymus_train_and_screen":
        return train_and_screen_self_payloads(args["self_samples"], args["candidates"])
    if name == "thymus_translate_schema":
        return translate_veteran_schema(
            args["payload"],
            args["rules"],
            direction=str(args.get("direction", "legacy_to_modern")),
        )
    if name == "thymus_waf_audit":
        return waf_audit(args)
    if name == "thymus_screen_mcp_payload":
        return screen_mcp_payloads(args["candidates"])
    if name == "thymus_train_profile":
        return train_profile(args["self_samples"])
    if name == "thymus_diff_schema":
        return diff_schema(args["self_samples"], args["candidates"])
    if name == "thymus_verify_license":
        return verify_license_token(args.get("token"))
    if name == "thymus_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
