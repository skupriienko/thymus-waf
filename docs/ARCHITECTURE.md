# Architecture: `thymus-waf` (v1.0.2)

`thymus-waf` blocks prompt-injected MCP tool calls and malformed JSON payloads that slip past static regex WAFs. It learns a structural **Self JSON topology** via immunological **negative selection**, flags **Non-Self anomalies**, and translates legacy-to-modern schemas—backed by a zero-dependency **`#![forbid(unsafe_code)]` Rust crate (`thymus_immune_core` / `thymus-immune-worker`)** with exact pure-Python fallback parity.

## System Pipeline (ASCII Architecture)

```text
+-----------------------------------------------------------------------+
|  Entrypoints: CLI (`thymus-waf` | `thymus-api-immune-waf`) | MCP      |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 1: Structural Self/Non-Self Engine (`thymus_waf/engine.py`)    |
|    - `train_profile` / `train_and_screen_self_payloads`               |
|    - `screen_mcp_payloads` : JSON-RPC 2.0 MCP call screening          |
|    - `translate_veteran_schema` / `diff_schema` / `waf_audit`         |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 2: Dual-Backend Dispatch (`thymus_waf/rust_core/`)             |
|  - `__init__.py` routes to `thymus-immune-worker --worker` (stdio)    |
|  - Newline-delimited JSON worker (`worker.py`), 4 MiB line guard      |
|  - Exact pure-Python parity fallback (`fallback.py`)                  |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 3: License Guard & Stdio MCP (`mcp_server.py`, 2026-07-28)     |
|  - 8 MCP tools + HMAC-SHA256 license verification (`license_guard.py`)|
+-----------------------------------------------------------------------+
```

## Module Layout & Real Symbols

| Module Path | Responsibility | Key Symbols / Contracts |
| :--- | :--- | :--- |
| `src/thymus_waf/engine.py` | High-level screening & schema API | `train_profile`, `train_and_screen_self_payloads`, `screen_mcp_payloads`, `translate_veteran_schema`, `diff_schema`, `waf_audit` |
| `src/thymus_waf/rust_core/__init__.py` | Rust-first dispatch | Routes calls to `thymus-immune-worker --worker` or `fallback.py` |
| `src/thymus_waf/rust_core/worker.py` | Native worker stdio bridge | Newline-delimited JSON protocol with `#![forbid(unsafe_code)]` Rust crate |
| `src/thymus_waf/rust_core/fallback.py` | Pure-Python parity engine | Reference implementation matching `thymus_immune_core` |
| `src/thymus_waf/cli.py` | CLI entrypoints (`thymus-waf`, `thymus-api-immune-waf`) | 9 subcommands (`screen`, `train-profile`, `translate`, `waf-audit`, `screen-mcp`, `diff-schema`, `verify-license`, `benchmark`, `mcp`) |
| `src/thymus_waf/mcp_server.py` | Stdio MCP server (`thymus-waf-mcp`) | 8 tools (`thymus_train_and_screen`, `thymus_translate_schema`, `thymus_waf_audit`, `thymus_screen_mcp_payload`, `thymus_train_profile`, `thymus_diff_schema`, `thymus_verify_license`, `thymus_benchmark`) |
| `src/thymus_waf/license_guard.py` | License check | Offline/online HMAC-SHA256 commercial license verification |
| `rust/` | Pure Safe Rust crate | `thymus_immune_core` / `thymus-immune-worker` (`#![forbid(unsafe_code)]`) |

## Core Correctness Invariants

1. **Self vs. Non-Self Structural Discrimination:** Learns benign JSON key/type topology (`train_profile`) and flags unexpected extra privileged fields, type confusion, and malformed MCP frames.
2. **4 MiB Line Guard:** `mcp_server.py` enforces a 4 MiB line ceiling to prevent unbounded stdio memory exhaustion.
3. **Zero Runtime Dependencies:** `dependencies = []` in `pyproject.toml`; pure stdlib Python `>=3.10`.
4. **Dual-Backend Parity:** `rust_core/worker.py` and `rust_core/fallback.py` return identical screening and translation results.
5. **Pure Safe Rust:** `rust/` builds under `#![forbid(unsafe_code)]`.
6. **Zero-Egress Screening:** Sensitive JSON-RPC/MCP payloads never leave the local host.

## End-to-End Execution Flow

1. **Train Self Profile:** Feed benign JSON/MCP samples to `train_profile` to build the expected structural topology.
2. **Screen Candidates:** Pass live JSON or MCP `tools/call` payloads through `screen_mcp_payloads` or `train_and_screen_self_payloads`.
3. **Dispatch Backend:** `rust_core/__init__.py` delegates to `thymus-immune-worker --worker` if built, or `fallback.py` transparently.
4. **Schema Translation / Diff:** Optionally run `translate_veteran_schema` or `diff_schema` to bridge legacy/modern API contracts.
5. **Emit Verdict:** Return deterministic JSON anomalies, audit report, or MCP tool response.

## Typing, Quality & Verification Gates

- **Type Checking:** `mypy` (`python_version = "3.10"`, `warn_return_any = true`, `warn_unused_configs = true`).
- **Linting & Style:** `ruff` (`line-length = 100`, `target-version = "py310"`).
- **Testing Matrix:** `pytest -W error`, `hypothesis>=6.100.0`, `cargo test --manifest-path rust/Cargo.toml -q`, and `python examples/quickstart.py`.
- **Compatibility:** POSIX Linux, Python 3.10–3.13. Dual-licensed Apache-2.0 / Community Seed + `LICENSE-COMMERCIAL.md` + `NOTICE`.

## Performance & Resource Profile

| Operation | Complexity | Backend | Network Egress |
| :--- | :---: | :---: | :---: |
| Self profile training | `O(n)` JSON keys/types | Safe Rust / Python | None (0 bytes) |
| MCP payload screening | `O(k)` payload size | Safe Rust / Python | None (0 bytes) |
| Legacy schema translation | `O(k)` payload size | Safe Rust / Python | None (0 bytes) |
| Stdio MCP line guard | Hard `4 MiB` cap | `mcp_server.py` | None (0 bytes) |

## AIAG-VDA FMEA (Failure Modes & Effects Analysis)

| # | Failure Mode | Effect | S | O | D | RPN | Mitigation |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | Poisoned sample inside Self training set | False-negative blind spot | 9 | 2 | 3 | 54 | Curate verified benign Self baseline |
| 2 | Oversized JSON-RPC line (`> 4 MiB`) | Memory exhaustion DoS | 8 | 2 | 2 | 32 | Hard 4 MiB line guard in `mcp_server.py` |
| 3 | Rust vs. Python fallback divergence | Inconsistent blocking | 8 | 2 | 2 | 32 | Shared parity suite for `worker.py` & `fallback.py` |
| 4 | Deployed as L4/DDoS or TLS terminator | Unprotected network edge | 9 | 2 | 2 | 36 | Documented behind reverse proxy / gateway |
| 5 | Binary/multipart upload passed | Unsupported input error | 5 | 3 | 2 | 30 | Explicit JSON-only contract |
| 6 | Malformed JSON payload | Unhandled parse exception | 5 | 3 | 2 | 30 | Clean rejection verdict |
| 7 | Non-UTF-8 stdin line | Decode crash | 4 | 3 | 2 | 24 | Strict UTF-8 boundary check |

## Security & Operational Boundaries

- **See `SECURITY.md`:** Vulnerability reporting policy is included.
- **Not a Network Packet Filter:** Place behind your reverse proxy or API gateway for L4/L7 DDoS and TLS termination.
- **Non-Goals:** `thymus-waf` does not scan binary/multipart uploads or act as a signature-based antivirus engine.

## Packaging & Aliases
- CLI: `thymus-waf` and `thymus-api-immune-waf` (9 subcommands).
- MCP: `thymus-waf-mcp` and `thymus-api-immune-waf-mcp` (8 tools, `2026-07-28`).
- Interactive Lab: `https://skupriienko.github.io/thymus-waf/`
- License: Apache-2.0 (`<200` employees & `<$10M` revenue Community Seed) + `LICENSE-COMMERCIAL.md`.

## Verification Summary
- `pytest -q` verifies Python API, CLI, and MCP contracts.
- `cargo test --manifest-path rust/Cargo.toml -q` verifies Pure Safe Rust core.
- `python examples/quickstart.py` confirms runnable end-to-end screening.

## Compatibility Matrix
- Python `3.10`, `3.11`, `3.12`, `3.13` (POSIX Linux).
- Rust edition 2021 (`#![forbid(unsafe_code)]`).
- MCP `protocolVersion: 2026-07-28`.
