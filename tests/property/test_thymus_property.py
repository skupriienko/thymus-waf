"""Hypothesis property tests for thymus-api-immune-waf."""
from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from thymus_api_immune_waf import train_and_screen_self_payloads, translate_veteran_schema


@given(st.lists(st.text(min_size=1, max_size=20), min_size=1, max_size=5))
def test_screening_counts_sum(names: list[str]) -> None:
    samples = [{"name": "alice", "n": 1}]
    cands = [{"name": nm, "n": 2} for nm in names]
    res = train_and_screen_self_payloads(samples, cands, backend="python")
    assert res["self_count"] + res["non_self_count"] == res["screened_count"]
    for item in res["results"]:
        assert 0.0 <= item["anomaly_score_0_100"] <= 100.0


@given(st.text(min_size=1, max_size=20))
def test_schema_roundtrip_rename(val: str) -> None:
    rules = {"renames": {"old_k": "new_k"}}
    fwd = translate_veteran_schema({"old_k": val}, rules, direction="legacy_to_modern", backend="python")
    bwd = translate_veteran_schema(
        fwd["translated_payload"], rules, direction="modern_to_legacy", backend="python"
    )
    assert bwd["translated_payload"]["old_k"] == val
