"""Unit and Rust/Python parity tests for thymus-waf."""

from __future__ import annotations

import pytest

from thymus_waf import (
    issue_offline_token,
    train_and_screen_self_payloads,
    translate_veteran_schema,
    using_rust_backend,
    verify_license_token,
)


def _strip_backend(res: dict[str, object]) -> dict[str, object]:
    return {k: v for k, v in res.items() if k != "backend"}


def test_rust_python_parity_all_engines() -> None:
    if not using_rust_backend():
        pytest.skip("Rust worker binary not built")

    self_samples = [
        {"user": "alice", "role": "viewer", "count": 5},
        {"user": "bob", "role": "editor", "count": 10},
    ]
    candidates = [
        {"user": "carol", "role": "viewer", "count": 7},
        {"user": "carol", "role": "viewer", "count": 7, "__proto__": {"admin": True}},
        {"user": "carol", "role": "viewer", "count": "not_an_int"},
    ]
    assert _strip_backend(
        train_and_screen_self_payloads(self_samples, candidates, backend="rust")
    ) == _strip_backend(train_and_screen_self_payloads(self_samples, candidates, backend="python"))

    payload = {"usr_id": "u1", "legacy_flag": True}
    rules = {
        "renames": {"usr_id": "user_id"},
        "defaults": {"schema_version": "v2"},
        "deprecations": ["legacy_flag"],
    }
    assert _strip_backend(
        translate_veteran_schema(payload, rules, direction="legacy_to_modern", backend="rust")
    ) == _strip_backend(
        translate_veteran_schema(payload, rules, direction="legacy_to_modern", backend="python")
    )
    assert _strip_backend(
        translate_veteran_schema(
            {"user_id": "u1"}, rules, direction="modern_to_legacy", backend="rust"
        )
    ) == _strip_backend(
        translate_veteran_schema(
            {"user_id": "u1"}, rules, direction="modern_to_legacy", backend="python"
        )
    )


def test_license_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("THYMUS_ENFORCE_LICENSE", raising=False)
    monkeypatch.delenv("THYMUS_LICENSE_TOKEN", raising=False)
    assert verify_license_token(None)["tier"] == "community_seed"

    tok = issue_offline_token("acme", tier="team")
    verified = verify_license_token(tok)
    assert verified["valid"] is True
    assert verified["tier"] == "team"

    assert verify_license_token("thymus_live_1234567890abcdef")["valid"] is True

    monkeypatch.setenv("THYMUS_ENFORCE_LICENSE", "1")
    assert verify_license_token(None)["valid"] is False
    assert verify_license_token("thymus_offline_acme_team_badbad")["valid"] is False
