# thymus-api-immune-waf

[![CI](https://github.com/skupriienko/thymus-api-immune-waf/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/thymus-api-immune-waf/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Zero-dependency API & MCP payload immune screener, schema translator, and WAF audit engine with Pure Safe Rust core.

## Why It Exists & Architecture

Modern APIs and MCP tool servers face prompt injection, schema drift, and malformed JSON payloads that slip past static regex WAFs. `thymus-api-immune-waf` profiles benign traffic, screens inbound API/MCP payloads against learned immune profiles, diffs schemas, and audits WAF coverage with a `#![forbid(unsafe_code)]` Rust core.

### Module Layout

- `waf_engine.py` — Profile training, payload screening, MCP payload inspection, schema translation, and schema diffing.
- `rust_core/` — Pure Safe Rust stdio worker with exact pure-Python fallback parity.
- `cli.py` & `mcp_server.py` — 9-subcommand CLI and stdio JSON-RPC 2.0 MCP server.
- `license_guard.py` — Commercial license token verification.

## Installation

```bash
pip install "git+https://github.com/skupriienko/thymus-api-immune-waf.git"
```

Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically if not built):

```bash
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

### CLI

```bash
thymus-api-immune-waf screen --input payload.json
thymus-api-immune-waf screen-mcp --input mcp_req.json
thymus-api-immune-waf benchmark
```

Available CLI subcommands: `screen`, `train-profile`, `translate`, `waf-audit`, `screen-mcp`, `diff-schema`, `verify-license`, `benchmark`, `mcp`.

### Python API

```python
from thymus_api_immune_waf.waf_engine import screen_mcp_payload

result = screen_mcp_payload({"method": "tools/call", "params": {"name": "read_file"}})
print(result)
```

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "thymus-api-immune-waf": {
      "command": "thymus-api-immune-waf-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `thymus_train_and_screen`, `thymus_translate_schema`, `thymus_waf_audit`, `thymus_screen_mcp_payload`, `thymus_train_profile`, `thymus_diff_schema`, `thymus_verify_license`, `thymus_benchmark`.

All MCP tools communicate over newline-delimited JSON-RPC 2.0 on `stdio` with deterministic outputs and zero external network calls.

## Development & Verification

```bash
pytest -q
cargo test --manifest-path rust/Cargo.toml -q
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
