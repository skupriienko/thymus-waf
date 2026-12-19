"""Runnable quickstart example for thymus-waf."""

from __future__ import annotations

import json

from thymus_waf import (
    screen_mcp_payloads,
    train_and_screen_self_payloads,
    translate_veteran_schema,
)


def main() -> None:
    self_samples = [
        {"user_id": 101, "action": "read", "resource": "doc_1"},
        {"user_id": 102, "action": "list", "resource": "doc_2"},
    ]
    candidates = [
        {"user_id": 103, "action": "read", "resource": "doc_3"},
        {"user_id": "104; DROP TABLE users", "action": "eval", "extra_admin": True},
    ]

    screen_res = train_and_screen_self_payloads(self_samples, candidates)
    mcp_res = screen_mcp_payloads(
        [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "read_file"}},
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "../../etc/passwd"},
            },
        ]
    )
    translated = translate_veteran_schema(
        {"userId": 42, "isActive": True},
        {"userId": "user_id", "isActive": "is_active"},
    )

    print("=== Immune Screening ===")
    print(json.dumps(screen_res, indent=2))
    print("\n=== MCP Screening ===")
    print(json.dumps(mcp_res, indent=2))
    print("\n=== Schema Translation ===")
    print(json.dumps(translated, indent=2))


if __name__ == "__main__":
    main()
