"""Deterministic mutation tests for thymus-api-immune-waf."""
from __future__ import annotations

from thymus_api_immune_waf import train_and_screen_self_payloads, translate_veteran_schema


def test_mutation_unknown_key_triggers_non_self() -> None:
    samples = [{"user": "alice", "count": 1}]
    clean = train_and_screen_self_payloads(samples, [{"user": "bob", "count": 2}])
    mutated = train_and_screen_self_payloads(samples, [{"user": "bob", "count": 2, "inject": "1=1"}])
    assert clean["non_self_count"] == 0
    assert mutated["non_self_count"] == 1


def test_mutation_type_flip_triggers_non_self() -> None:
    samples = [{"user": "alice", "count": 1}]
    mutated = train_and_screen_self_payloads(samples, [{"user": "bob", "count": "bad"}])
    assert mutated["non_self_count"] == 1
    assert mutated["results"][0]["violations"][0]["code"] == "TYPE_MASK_MISMATCH"


def test_mutation_deprecated_key_emits_warning() -> None:
    clean = translate_veteran_schema({"new_k": 1}, {"deprecations": ["old_k"]})
    dep = translate_veteran_schema({"old_k": 1}, {"deprecations": ["old_k"]})
    assert len(clean["deprecation_warnings"]) == 0
    assert len(dep["deprecation_warnings"]) == 1
