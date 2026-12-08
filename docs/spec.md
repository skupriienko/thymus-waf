# thymus-waf Specification

## Purpose

`thymus-waf` provides zero-dependency immunological negative-selection screening for JSON API and MCP payloads, alongside bidirectional legacy-to-modern schema translation. It learns a structural Self profile from benign JSON traffic and flags Non-Self structural drift, unexpected fields, or injection-like anomalies.

## Architecture

1. **Public Python API (`thymus_waf.engine`)**
   - `train_profile(self_samples)`: Builds a structural Self topology from benign JSON samples.
   - `train_and_screen_self_payloads(self_samples, candidates)`: Trains a Self profile and screens candidate payloads.
   - `screen_mcp_payloads(payloads)`: Screens JSON-RPC / MCP payloads against baseline Self expectations.
   - `translate_veteran_schema(payload, rules, direction="legacy_to_modern")`: Bidirectional legacy-to-modern schema key translation.
   - `diff_schema(...)` & `waf_audit(...)`: Structural schema diffing and combined screening/translation audits.

2. **Rust-First Dispatch (`thymus_waf.rust_core`)**
   - `worker.py`: Locates `thymus-immune-worker` and communicates over newline-delimited JSON stdio (`--worker`).
   - `fallback.py`: Pure-Python implementation with exact parity when the Rust binary is absent.

3. **Pure Safe Rust Core (`rust/`)**
   - `#![forbid(unsafe_code)]` enforced at crate root (`src/lib.rs` and `src/main.rs`).
   - Zero external crate dependencies.

4. **CLI (`thymus-waf`) & MCP Server (`thymus-waf-mcp`)**
   - 9 CLI subcommands: `screen`, `train-profile`, `translate`, `waf-audit`, `screen-mcp`, `diff-schema`, `verify-license`, `benchmark`, `mcp`.
   - Stdio JSON-RPC 2.0 MCP server (`protocolVersion`: `2026-07-28`) with 4 MiB line guard.
