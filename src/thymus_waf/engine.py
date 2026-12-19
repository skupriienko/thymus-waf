"""Public high-level API for thymus-waf."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import (
    train_and_screen_self_payloads_raw,
    translate_veteran_schema_raw,
)

BASELINE_MCP_SELF_SAMPLES: list[dict[str, Any]] = [
    {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {"protocolVersion": "2026-07-28"},
    },
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "ping", "arguments": {}},
    },
]


def train_and_screen_self_payloads(
    self_samples: Sequence[Any],
    candidates: Sequence[Any],
    *,
    entropy_margin: float = 1.0,
    len_margin_ratio: float = 1.5,
    backend: str = "auto",
) -> dict[str, Any]:
    """Learn structural Self JSON/API/MCP profiles and screen Non-Self anomalies."""
    return train_and_screen_self_payloads_raw(
        self_samples,
        candidates,
        entropy_margin=entropy_margin,
        len_margin_ratio=len_margin_ratio,
        backend=backend,
    )


def translate_veteran_schema(
    payload: Mapping[str, Any],
    rules: Mapping[str, Any],
    *,
    direction: str = "legacy_to_modern",
    backend: str = "auto",
) -> dict[str, Any]:
    """Translate legacy-to-modern (or modern-to-legacy) API payloads with deprecation telemetry."""
    return translate_veteran_schema_raw(payload, rules, direction=direction, backend=backend)


def train_profile(self_samples: Sequence[Any], *, backend: str = "auto") -> dict[str, Any]:
    """Train a Self profile and return learned topology counts."""
    res = train_and_screen_self_payloads(self_samples, [], backend=backend)
    return {
        "trained_sample_count": res["trained_sample_count"],
        "learned_path_count": res["learned_path_count"],
        "backend": res["backend"],
    }


def screen_mcp_payloads(candidates: Sequence[Any], *, backend: str = "auto") -> dict[str, Any]:
    """Screen candidate JSON-RPC/MCP payloads against baseline MCP Self samples."""
    return train_and_screen_self_payloads(BASELINE_MCP_SELF_SAMPLES, candidates, backend=backend)


def waf_audit(bundle: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Run both Self/Non-Self screening and schema translation on a bundle."""
    screening = train_and_screen_self_payloads(
        bundle.get("self_samples", []),
        bundle.get("candidates", []),
        backend=backend,
    )
    translation = translate_veteran_schema(
        bundle.get("payload", {}),
        bundle.get("rules", {}),
        direction=str(bundle.get("direction", "legacy_to_modern")),
        backend=backend,
    )
    return {
        "screening": screening,
        "translation": translation,
        "backend": screening["backend"],
    }


def diff_schema(
    self_samples: Sequence[Any], candidates: Sequence[Any], *, backend: str = "auto"
) -> dict[str, Any]:
    """Extract unknown topology keys from candidate payloads relative to Self samples."""
    res = train_and_screen_self_payloads(self_samples, candidates, backend=backend)
    unknown_paths: list[str] = []
    for item in res["results"]:
        for v in item["violations"]:
            if v["code"] == "UNKNOWN_TOPOLOGY_KEY" and v["path"] not in unknown_paths:
                unknown_paths.append(v["path"])
    return {
        "learned_path_count": res["learned_path_count"],
        "unknown_paths": sorted(unknown_paths),
        "non_self_count": res["non_self_count"],
        "backend": res["backend"],
    }
