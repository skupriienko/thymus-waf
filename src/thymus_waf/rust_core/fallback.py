"""Pure-Python fallback parity engine for thymus-waf."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any


def _shannon_entropy(raw: bytes) -> float:
    if not raw:
        return 0.0
    counts: dict[int, int] = {}
    for b in raw:
        counts[b] = counts.get(b, 0) + 1
    n = len(raw)
    ent = 0.0
    for c in counts.values():
        p = c / n
        ent -= p * math.log2(p)
    return ent


def _flatten_value(val: Any, prefix: str, out: list[tuple[str, str, float, float]]) -> None:
    if val is None:
        if prefix:
            out.append((prefix, "null", 0.0, 0.0))
    elif isinstance(val, bool):
        if prefix:
            out.append((prefix, "bool", 1.0, 0.0))
    elif isinstance(val, int):
        if prefix:
            out.append((prefix, "int", 1.0, 0.0))
    elif isinstance(val, float):
        if prefix:
            out.append((prefix, "float", 1.0, 0.0))
    elif isinstance(val, str):
        if prefix:
            raw = val.encode("utf-8")
            out.append((prefix, "str", float(len(val)), _shannon_entropy(raw)))
    elif isinstance(val, list):
        if prefix:
            out.append((prefix, "array", float(len(val)), 0.0))
        elem_path = f"{prefix}[]"
        for item in val:
            _flatten_value(item, elem_path, out)
    elif isinstance(val, Mapping):
        if prefix:
            out.append((prefix, "object", float(len(val)), 0.0))
        for k, v in val.items():
            if isinstance(k, str):
                next_path = f"{prefix}.{k}" if prefix else k
                _flatten_value(v, next_path, out)


def ping() -> dict[str, Any]:
    return {
        "pong": True,
        "worker": "python-fallback",
        "forbid_unsafe": True,
    }


def train_and_screen_self_payloads(
    self_samples: Sequence[Any],
    candidates: Sequence[Any],
    *,
    entropy_margin: float = 1.0,
    len_margin_ratio: float = 1.5,
) -> dict[str, Any]:
    e_margin = max(0.0, float(entropy_margin))
    l_ratio = max(1.0, float(len_margin_ratio))

    profiles: dict[str, tuple[set[str], float, float]] = {}
    for sample in self_samples:
        obs: list[tuple[str, str, float, float]] = []
        _flatten_value(sample, "", obs)
        for path, tname, length, ent in obs:
            if path not in profiles:
                profiles[path] = ({tname}, length, ent)
            else:
                types, max_len, max_ent = profiles[path]
                types.add(tname)
                profiles[path] = (types, max(max_len, length), max(max_ent, ent))

    results: list[dict[str, Any]] = []
    self_count = 0
    non_self_count = 0

    for idx, cand in enumerate(candidates):
        obs = []
        _flatten_value(cand, "", obs)
        violations: list[dict[str, Any]] = []

        if self_samples:
            for path, tname, length, ent in obs:
                if path in profiles:
                    types, max_len, max_ent = profiles[path]
                    if tname not in types:
                        violations.append(
                            {
                                "code": "TYPE_MASK_MISMATCH",
                                "path": path,
                                "observed": tname,
                            }
                        )
                    max_allowed_len = max(16.0, max_len * l_ratio)
                    if length > max_allowed_len:
                        violations.append(
                            {
                                "code": "LENGTH_QUANTILE_BREACH",
                                "path": path,
                                "observed": length,
                            }
                        )
                    if ent > max_ent + e_margin:
                        violations.append(
                            {
                                "code": "ENTROPY_BOUND_BREACH",
                                "path": path,
                                "observed": round(ent, 2),
                            }
                        )
                else:
                    violations.append(
                        {
                            "code": "UNKNOWN_TOPOLOGY_KEY",
                            "path": path,
                            "observed": tname,
                        }
                    )

        is_self = len(violations) == 0
        if is_self:
            self_count += 1
        else:
            non_self_count += 1
        anomaly_score = round(min(100.0, max(0.0, len(violations) * 35.0)), 2)
        results.append(
            {
                "index": idx,
                "verdict": "self" if is_self else "non_self",
                "anomaly_score_0_100": anomaly_score,
                "violations": violations,
            }
        )

    return {
        "trained_sample_count": len(self_samples),
        "learned_path_count": len(profiles),
        "screened_count": len(candidates),
        "self_count": self_count,
        "non_self_count": non_self_count,
        "results": results,
        "backend": "python",
    }


def translate_veteran_schema(
    payload: Mapping[str, Any],
    rules: Mapping[str, Any],
    *,
    direction: str = "legacy_to_modern",
) -> dict[str, Any]:
    dir_norm = direction.strip()
    rename_map: dict[str, str] = {}
    renames = rules.get("renames")
    if isinstance(renames, Mapping):
        for leg, mod_k in renames.items():
            if isinstance(leg, str) and isinstance(mod_k, str):
                if dir_norm == "modern_to_legacy":
                    rename_map[mod_k] = leg
                else:
                    rename_map[leg] = mod_k
    elif isinstance(renames, Sequence) and not isinstance(renames, (str, bytes)):
        for pair in renames:
            if isinstance(pair, (list, tuple)) and len(pair) >= 2:
                leg, mod_k = pair[0], pair[1]
                if isinstance(leg, str) and isinstance(mod_k, str):
                    if dir_norm == "modern_to_legacy":
                        rename_map[mod_k] = leg
                    else:
                        rename_map[leg] = mod_k

    deprecations: set[str] = set()
    deps_raw = rules.get("deprecations")
    if isinstance(deps_raw, Sequence) and not isinstance(deps_raw, (str, bytes)):
        deprecations = {d for d in deps_raw if isinstance(d, str)}

    translated: dict[str, Any] = {}
    renamed_count = 0
    deprecation_warnings: list[str] = []

    for k, v in payload.items():
        if k in deprecations:
            deprecation_warnings.append(
                f"Deprecated field '{k}' encountered during {dir_norm} translation."
            )
        if k in rename_map:
            translated[rename_map[k]] = v
            renamed_count += 1
        else:
            translated[k] = v

    defaulted_count = 0
    defaults = rules.get("defaults")
    if isinstance(defaults, Mapping):
        for dk, dv in defaults.items():
            if isinstance(dk, str) and dk not in translated:
                translated[dk] = dv
                defaulted_count += 1

    return {
        "direction": dir_norm,
        "translated_payload": translated,
        "renamed_count": renamed_count,
        "defaulted_count": defaulted_count,
        "deprecation_warnings": deprecation_warnings,
        "backend": "python",
    }
