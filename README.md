# thymus-waf

![Version](https://img.shields.io/badge/version-1.0.1-blue.svg) [![CI](https://github.com/skupriienko/thymus-waf/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/thymus-waf/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Block prompt-injected MCP tool calls and malformed JSON payloads that slip past static regex WAFs. `thymus-waf` learns Self JSON topology via immunological negative selection, flags Non-Self anomalies, and translates legacy-to-modern schemas with a `#![forbid(unsafe_code)]` Rust core.

## The Problem
Static regex WAF rules break on nested JSON-RPC / MCP payloads and miss structural schema drift, extra privileged fields, or type-confusion attacks that do not match known SQLi/XSS signatures. `thymus-waf` profiles benign traffic to learn a structural Self baseline, rejects Non-Self anomalies deterministically, and bridges legacy/modern API schemas without runtime dependencies.

## Installation

```bash
pip install "git+https://github.com/skupriienko/thymus-waf.git"
```

Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically if not built):

```bash
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

Overview of this section for `thymus-waf`.

### CLI

```bash
thymus-waf screen payload.json
thymus-waf screen-mcp mcp_req.json
thymus-waf benchmark
```

Available CLI subcommands: `screen`, `train-profile`, `translate`, `waf-audit`, `screen-mcp`, `diff-schema`, `verify-license`, `benchmark`, `mcp`.

### Python API

```python
from thymus_waf import screen_mcp_payloads, train_and_screen_self_payloads

result = screen_mcp_payloads(
    [{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "read_file"}}]
)
print(result)
```

See [examples/quickstart.py](examples/quickstart.py) for a full runnable walkthrough.

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "thymus-waf": {
      "command": "thymus-waf-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `thymus_train_and_screen`, `thymus_translate_schema`, `thymus_waf_audit`, `thymus_screen_mcp_payload`, `thymus_train_profile`, `thymus_diff_schema`, `thymus_verify_license`, `thymus_benchmark`.

## Technical Architecture & Specialist Reference

- **`thymus_waf/engine.py`**: High-level API for Self profile training (`train_profile`), candidate screening (`train_and_screen_self_payloads`), MCP payload screening (`screen_mcp_payloads`), bidirectional schema translation (`translate_veteran_schema`), `diff_schema`, and `waf_audit`.
- **`thymus_waf/rust_core/`**: Rust-first dispatch (`__init__.py`) to `thymus-immune-worker --worker` over newline-delimited JSON stdio (`worker.py`), with deterministic pure-Python parity (`fallback.py`).
- **`thymus_waf/cli.py` & `thymus_waf/mcp_server.py`**: 9-subcommand CLI and zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`, 4 MiB line guard).
- **`thymus_waf/license_guard.py`**: Offline/online HMAC-SHA256 commercial license verification.
- **`rust/`**: Zero-dependency `#![forbid(unsafe_code)]` Rust crate (`thymus_immune_core` / `thymus-immune-worker`).
- See [docs/spec.md](docs/spec.md) for the full specification.

## Competitive Comparison Matrix

| Capability | `thymus-waf` | Heavyweight SaaS / Platform | Ad-Hoc Scripts | Manual Process |
| :--- | :--- | :--- | :--- | :--- |
| Deterministic local execution | Yes | Cloud-dependent | Fragile | N/A |
| Zero cloud lock-in | Yes | Vendor lock-in | Local only | N/A |
| CLI & MCP stdio integration | Built-in | REST API / plugins | Custom wrapper | None |
| Auditability & reproducibility | High (pure JSON I/O) | Opaque state | Variable | Low |
| Setup overhead | Minimal (`pip install -e .`) | High | Medium | None |

## When NOT to Use

- **Layer-4/Layer-7 DDoS or TLS termination**: `thymus-waf` inspects parsed JSON/MCP payload structures; place it behind your reverse proxy or API gateway, not as a network-level packet filter.
- **Unstructured binary or multipart file uploads**: Inputs must be JSON objects or JSON-RPC payloads.
- **Signature-based malware/antivirus scanning**: `thymus-waf` models structural Self vs. Non-Self JSON topology, not binary file signatures.

## Development & Verification

```bash
pytest -q
cargo test --manifest-path rust/Cargo.toml -q
python examples/quickstart.py
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
