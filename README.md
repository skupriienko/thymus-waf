# thymus-api-immune-waf

> **Zero-Dependency Immunological Negative-Selection API/MCP WAF & Bidirectional Legacy-to-Modern Schema Adapter.**

- **Version:** `1.0.0` · **License:** `Apache-2.0` + [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) (Community Seed Free `<200` employees; `$139/mo` Team/Enterprise)
- **Runtime Dependencies:** `0` (`Python >=3.10` stdlib + `#![forbid(unsafe_code)]` Pure Safe Rust worker `thymus-immune-worker`)
- **MCP Protocol:** `2026-07-28` (`thymus-api-immune-waf-mcp`, 8 tools, 4 MiB stdin guard)

## Quickstart

```bash
pip install -e .
thymus-api-immune-waf screen payloads.json
thymus-api-immune-waf benchmark --iterations 200
```

## CLI Subcommands (9)

- `screen <payloads.json>` — Learn structural Self profile and screen candidate JSON payloads
- `train-profile <samples.json>` — Inspect learned Self key topology, type masks, and entropy bounds
- `translate <adapter.json>` — Bidirectional legacy-to-modern schema translation with deprecation telemetry
- `waf-audit <bundle.json>` — Combined screening + schema translation audit
- `screen-mcp <candidates.json>` — Screen JSON-RPC/MCP payloads against baseline MCP Self profile
- `diff-schema <payloads.json>` — Compare candidate keys against Self topology
- `verify-license` — Community Seed or HMAC-SHA256 commercial token check
- `benchmark` — Python fallback vs Pure Safe Rust worker latency comparison
- `mcp` — Stdio JSON-RPC 2.0 MCP server (`2026-07-28`)
