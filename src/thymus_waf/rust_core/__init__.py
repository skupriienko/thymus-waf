"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'thymus-immune-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def train_and_screen_self_payloads_raw(
    self_samples: Sequence[Any],
    candidates: Sequence[Any],
    *,
    entropy_margin: float = 1.0,
    len_margin_ratio: float = 1.5,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_self = list(self_samples)
    norm_cand = list(candidates)
    res = _dispatch(
        "train_and_screen_self_payloads",
        {
            "self_samples": norm_self,
            "candidates": norm_cand,
            "entropy_margin": entropy_margin,
            "len_margin_ratio": len_margin_ratio,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.train_and_screen_self_payloads(
            norm_self,
            norm_cand,
            entropy_margin=entropy_margin,
            len_margin_ratio=len_margin_ratio,
        )
    )


def translate_veteran_schema_raw(
    payload: Mapping[str, Any],
    rules: Mapping[str, Any],
    *,
    direction: str = "legacy_to_modern",
    backend: str = "auto",
) -> dict[str, Any]:
    norm_p = dict(payload)
    norm_r = dict(rules)
    res = _dispatch(
        "translate_veteran_schema",
        {"payload": norm_p, "rules": norm_r, "direction": direction},
        backend,
    )
    return (
        res
        if res is not None
        else fallback.translate_veteran_schema(norm_p, norm_r, direction=direction)
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    self_samples = [{"user": "alice", "role": "viewer", "count": 5}]
    candidates = [
        {"user": "bob", "role": "editor", "count": 8},
        {"user": "carol", "role": "viewer", "count": 7, "__proto__": {"admin": True}},
    ]
    payload = {"usr_id": "u1", "legacy_flag": True}
    rules: dict[str, Any] = {
        "renames": {"usr_id": "user_id"},
        "defaults": {"schema_version": "v2"},
        "deprecations": ["legacy_flag"],
    }

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.train_and_screen_self_payloads(self_samples, candidates)
        fallback.translate_veteran_schema(payload, rules)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            train_and_screen_self_payloads_raw(self_samples, candidates, backend="rust")
            translate_veteran_schema_raw(payload, rules, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }
