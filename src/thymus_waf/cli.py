"""Command-line interface for thymus-waf (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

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


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any, *, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="thymus-waf",
        description="Immunological negative-selection API/MCP WAF and bidirectional schema translator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scr = sub.add_parser("screen", help="Train Self profile and screen candidate JSON payloads")
    p_scr.add_argument("input_json", type=Path)
    p_scr.add_argument("--json", action="store_true")

    p_tp = sub.add_parser("train-profile", help="Learn Self profile topology from samples")
    p_tp.add_argument("input_json", type=Path)
    p_tp.add_argument("--json", action="store_true")

    p_tr = sub.add_parser("translate", help="Translate legacy-to-modern or modern-to-legacy schema")
    p_tr.add_argument("input_json", type=Path)
    p_tr.add_argument("--direction", default=None)
    p_tr.add_argument("--json", action="store_true")

    p_waf = sub.add_parser("waf-audit", help="Run combined screening and schema translation audit")
    p_waf.add_argument("input_json", type=Path)
    p_waf.add_argument("--json", action="store_true")

    p_mcp_s = sub.add_parser(
        "screen-mcp", help="Screen JSON-RPC/MCP payloads against baseline Self profile"
    )
    p_mcp_s.add_argument("input_json", type=Path)
    p_mcp_s.add_argument("--json", action="store_true")

    p_diff = sub.add_parser("diff-schema", help="Compare candidate keys against Self topology")
    p_diff.add_argument("input_json", type=Path)
    p_diff.add_argument("--json", action="store_true")

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or Commercial license token"
    )
    p_lic.add_argument("--token", default=None)
    p_lic.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "screen":
        payload = _read_json_input(args.input_json)
        _emit(
            train_and_screen_self_payloads(
                payload.get("self_samples", []),
                payload.get("candidates", []),
            ),
            as_json=True,
        )
        return 0
    if args.command == "train-profile":
        payload = _read_json_input(args.input_json)
        samples = payload["self_samples"] if isinstance(payload, dict) else payload
        _emit(train_profile(samples), as_json=True)
        return 0
    if args.command == "translate":
        payload = _read_json_input(args.input_json)
        direction = args.direction or payload.get("direction", "legacy_to_modern")
        _emit(
            translate_veteran_schema(
                payload.get("payload", {}),
                payload.get("rules", {}),
                direction=direction,
            ),
            as_json=True,
        )
        return 0
    if args.command == "waf-audit":
        payload = _read_json_input(args.input_json)
        _emit(waf_audit(payload), as_json=True)
        return 0
    if args.command == "screen-mcp":
        payload = _read_json_input(args.input_json)
        cands = payload["candidates"] if isinstance(payload, dict) else payload
        _emit(screen_mcp_payloads(cands), as_json=True)
        return 0
    if args.command == "diff-schema":
        payload = _read_json_input(args.input_json)
        _emit(
            diff_schema(payload.get("self_samples", []), payload.get("candidates", [])),
            as_json=True,
        )
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token), as_json=True)
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations), as_json=True)
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
