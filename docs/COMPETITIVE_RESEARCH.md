# Competitive Research: `thymus-waf`

## Executive Summary

Securing **Model Context Protocol (MCP)** tool calls and nested JSON-RPC payloads exposes blind spots in traditional regex WAFs (**OWASP Coraza**, **ModSecurity + OWASP CRS**). While a new wave of open-source MCP firewalls (**`ressl/mcp-firewall`**, **`pipelab-org/pipelock`**, **`evwalt/mcp-guardrail-gateway`**, **`NeuZhou/mcp-firewall`**, **`GT-Projects256/mcpguard`**) applies YAML RBAC, SSRF allowlists, and prompt-injection classifiers, `thymus-waf` applies **immunological negative selection** (Forrest et al., *IEEE S&P* 1994) to learn a deterministic **Self JSON topology** and reject **Non-Self** schema drift, extra privileged fields, and type-confusion anomalies—backed by a `#![forbid(unsafe_code)]` Rust worker with zero runtime dependencies.

## Key Research Findings (Cited)

1. **Forrest et al. (1994) established negative selection for computer self–nonself discrimination.** Published in *IEEE Symposium on Research in Security and Privacy* (DOI `10.1109/risp.1994.296580`), it defines anomaly detection by profiling benign "Self" behavior and flagging deviations as "Non-Self" ([doi:10.1109/risp.1994.296580](https://doi.org/10.1109/risp.1994.296580)).
2. **OWASP Coraza + CRS v4 is the leading open-source ModSecurity-compatible WAF.** Written in Go, Coraza embeds in Caddy/Envoy and parses structured JSON bodies, but relies primarily on static SecLang signatures rather than learned Self JSON topology ([corazawaf/coraza](https://github.com/corazawaf/coraza), [coreruleset/coreruleset](https://github.com/coreruleset/coreruleset)).
3. **Dedicated open-source MCP firewalls focus on policy, SSRF, and injection scanning.** `ressl/mcp-firewall` (Python RBAC/audit proxy), `pipelab-org/pipelock` (HTTP/WS/MCP/A2A firewall with signed receipts), `evwalt/mcp-guardrail-gateway` (JWT scopes + SSRF allowlisting), and `NeuZhou/mcp-firewall` (SHA-256 tool pinning + YAML policies) address runtime tool-call defense ([ressl/mcp-firewall](https://github.com/ressl/mcp-firewall), [pipelab-org/pipelock](https://github.com/pipelab-org/pipelock), [evwalt/mcp-guardrail-gateway](https://github.com/evwalt/mcp-guardrail-gateway), [NeuZhou/mcp-firewall](https://github.com/NeuZhou/mcp-firewall)).
4. **OWASP MCP Top 10 highlights indirect prompt injection and tool poisoning.** `GT-Projects256/mcpguard` and OWASP guidance emphasize inspecting both tool parameters and tool responses ([owasp.org](https://owasp.org/), [GT-Projects256/mcpguard](https://github.com/GT-Projects256/mcpguard)).
5. **Traditional prompt-guardrail classifiers (Lakera Guard, Rebuff) target natural-language text, not JSON topology.** Lightweight Rust alternatives like `jailguard` emerge as Rebuff is archived, leaving a gap for deterministic structural JSON/MCP screening ([github.com](https://github.com/)).
6. **Zero-dependency Rust+Python parity keeps screening fast inside local stdio MCP loops.** `thymus-waf` ships a 4 MiB line guard and 8 MCP tools (`2026-07-28`) with zero external dependencies.

## Competitor Profiles

### 1. OWASP Coraza (`corazawaf/coraza`) + OWASP CRS
- **Architecture:** Go-based ModSecurity-compatible WAF engine running SecLang rules and CRS v4.
- **Strengths:** Mature L7 HTTP inspection, Envoy/Caddy embedding, strong SQLi/XSS virtual patching.
- **Limitations:** Static signature focus; requires custom SecLang rules to catch structural JSON-RPC drift or extra privileged fields.

### 2. `ressl/mcp-firewall` & `evwalt/mcp-guardrail-gateway`
- **Architecture:** Python policy enforcement proxies sitting between MCP clients and servers.
- **Strengths:** YAML RBAC policies, JWT session binding, SSRF/IP allowlisting (`169.254.169.254`), and outbound secret scrubbing.
- **Limitations:** Policy-list driven rather than immunological Self JSON topology learning or legacy-to-modern schema translation.

### 3. `pipelab-org/pipelock` & `NeuZhou/mcp-firewall`
- **Architecture:** Runtime AI agent firewalls inspecting HTTP/WS/MCP/A2A traffic with tool-description scanning and SHA-256 rug-pull pinning.
- **Strengths:** Broad multi-transport coverage and mediator-signed action receipts.
- **Limitations:** Heavier proxy infrastructure than a zero-dep embeddable Python/Rust library with `diff_schema` and `translate_veteran_schema`.

### 4. `GT-Projects256/mcpguard`
- **Architecture:** Open-source firewall mapping runtime controls to OWASP MCP Top 10.
- **Strengths:** Compliance-oriented audit logs for MCP deployments.
- **Limitations:** Does not provide immunological Self/Non-Self JSON topology training or Pure Safe Rust worker parity.

## Competitive Comparison Matrix

| Dimension | `thymus-waf` | Coraza + OWASP CRS | `ressl/mcp-firewall` | `pipelock` | `NeuZhou/mcp-firewall` | `mcpguard` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Negative Selection (Self JSON)** | **Built-in** | No | No | No | No | No |
| **Legacy Schema Translation** | **Built-in** | No | No | No | No | No |
| **Schema Diff (`diff_schema`)** | **Built-in** | No | No | No | No | No |
| **HTTP/L7 SQLi/XSS CRS Rules** | No | **Yes (CRS v4)** | Partial | Partial | Partial | Partial |
| **SSRF / Egress Allowlisting** | No | Via rules | **Yes** | **Yes** | Partial | Yes |
| **Tool Rug-Pull SHA-256 Pinning** | No | No | No | **Yes** | **Yes** | Partial |
| **Pure Safe Rust Core** | Yes (`forbid(unsafe_code)`) | Go | Python | Go/Rust | Proxy | Proxy |
| **Stdio MCP Server (8 tools)** | **Built-in** | No | Proxy | Proxy | Proxy | Proxy |
| **Runtime Dependencies** | `dependencies = []` | Go binary | Python deps | Binary | Proxy | Proxy |
| **License** | Apache-2.0 + SLA | Apache-2.0 | Open source | Open source | Open source | Open source |

## When Competitors Are Strictly Superior

- **Choose OWASP Coraza + CRS v4** for L7 HTTP reverse-proxy virtual patching, SQLi/XSS signature blocking, and Envoy/Caddy production edge deployments.
- **Choose `evwalt/mcp-guardrail-gateway` or `ressl/mcp-firewall`** when you need JWT session binding, YAML RBAC policies, and SSRF/cloud-metadata IP blocking.
- **Choose `pipelock` or `NeuZhou/mcp-firewall`** when you need multi-transport (HTTP/WS/A2A) mediation and SHA-256 tool-description rug-pull pinning.
- **Choose dedicated reverse proxies / cloud WAFs** for L4/L7 DDoS mitigation and TLS termination.

## Verified Primary Sources

1. Self-nonself discrimination in a computer — Forrest et al. (*IEEE S&P*, 1994): https://doi.org/10.1109/risp.1994.296580
2. `corazawaf/coraza`: https://github.com/corazawaf/coraza
3. `coreruleset/coreruleset`: https://github.com/coreruleset/coreruleset
4. `ressl/mcp-firewall`: https://github.com/ressl/mcp-firewall
5. `pipelab-org/pipelock`: https://github.com/pipelab-org/pipelock
6. `evwalt/mcp-guardrail-gateway`: https://github.com/evwalt/mcp-guardrail-gateway
7. `NeuZhou/mcp-firewall`: https://github.com/NeuZhou/mcp-firewall
8. `GT-Projects256/mcpguard`: https://github.com/GT-Projects256/mcpguard
9. OWASP Foundation: https://owasp.org/
10. `modelcontextprotocol/python-sdk` (MCP transport reference): https://github.com/modelcontextprotocol/python-sdk

## Evaluation & Adoption Rubric

| Criterion | Question to Ask Before Adopting `thymus-waf` | Target Answer |
| :--- | :--- | :--- |
| **JSON/MCP Structural Drift** | Do you want to catch extra fields & type confusion without regexes? | Yes — Self/Non-Self negative selection |
| **Legacy Schema Migration** | Do you need bidirectional `translate_veteran_schema`? | Yes — built-in translator & `diff_schema` |
| **L4/DDoS / TLS** | Do you need network-level packet filtering? | No — place behind reverse proxy / Coraza |
| **Zero-Dep Local Core** | Do you want zero Python deps + Safe Rust parity? | Yes — `dependencies = []` |

## Recommended Defense-in-Depth Stack
1. **Network Edge:** Terminate TLS and block DDoS/SQLi/XSS with Envoy/Caddy + OWASP Coraza + CRS v4.
2. **MCP Policy Proxy:** Enforce SSRF allowlists, JWT scopes, and tool-pinning with `pipelock` or `mcp-firewall`.
3. **Structural Payload Screening:** Run `thymus-waf` (`screen_mcp_payloads` / `train_profile`) to catch Non-Self JSON topology anomalies and translate legacy schemas.

## Summary of Differentiators
1. **Immunological negative selection:** Grounded in Forrest et al. (1994) for structural Self/Non-Self JSON screening.
2. **Legacy schema translator:** `translate_veteran_schema` and `diff_schema` included.
3. **Pure Safe Rust core:** `#![forbid(unsafe_code)]` worker (`thymus-immune-worker`) with pure-Python fallback.
4. **4 MiB stdio guard:** Protects local MCP servers from oversized payload DoS.
5. **Zero runtime dependencies:** `dependencies = []`, Python 3.10–3.13, Apache-2.0 + SLA.
6. **Dual CLI + 8-tool MCP:** `thymus-waf` and `thymus-waf-mcp` (plus legacy aliases).

## Quick Selection Guide
- **Structural Self/Non-Self JSON/MCP screening + schema translation** -> `thymus-waf`
- **HTTP L7 WAF / SQLi / XSS signatures** -> OWASP Coraza + CRS v4
- **SSRF / JWT / RBAC MCP proxy** -> `evwalt/mcp-guardrail-gateway` / `ressl/mcp-firewall`
- **Multi-transport mediation & rug-pull pinning** -> `pipelock` / `NeuZhou/mcp-firewall`

## Open Questions for Ongoing Evaluation
1. Measuring false-positive rates on evolving MCP server schemas across real-world agent swarms.
2. Pairing `train_profile` snapshots with GitOps schema version pinning.
3. Benchmarking `thymus-immune-worker` vs. `fallback.py` on deeply nested JSON-RPC payloads.
4. Publishing integration recipes alongside Coraza/Envoy and `pipelock`.
5. Maintaining zero external runtime dependencies across Python 3.14+.

## Adoption Checklist
- [ ] Capture a verified benign JSON/MCP baseline with `thymus-waf train-profile`.
- [ ] Run `thymus-waf screen-mcp` against test payloads including extra privileged fields.
- [ ] Optionally build `rust/` (`cargo build --manifest-path rust/Cargo.toml --release`).
- [ ] Register `thymus-waf-mcp` in local zero-egress agent configs.
- [ ] Keep `pytest -q`, `cargo test`, and `python examples/quickstart.py` green.

## Key Operational Takeaways
- Static regex WAFs miss structural JSON-RPC anomalies that immunological Self/Non-Self profiling catches immediately.
- Pairing `thymus-waf` with network-edge WAFs (Coraza) and policy proxies (`pipelock`) delivers layered MCP defense.
- Zero external runtime dependencies keep local adoption fast and deterministic.

## Standards & Ecosystem Alignment
- **Forrest et al. (1994):** Negative selection theoretical foundation (`10.1109/risp.1994.296580`).
- **OWASP MCP Top 10:** Complements policy-based controls with structural payload verification.
- **JSON-RPC 2.0 / MCP `2026-07-28`:** Native 8-tool Stdio transport with 4 MiB line guard.
- **Pure Safe Rust:** `#![forbid(unsafe_code)]` worker with exact Python parity.
- **Zero Egress:** Strictly local screening with zero telemetry.
- **Dual License:** Apache-2.0 Community Seed + `LICENSE-COMMERCIAL.md`.

## Release & Maintenance Checklist
- Keep `thymus_immune_core` and `fallback.py` parity tests green on every change.
- Verify `4 MiB` stdio line guard prevents unbounded memory allocation.
- Preserve Apache-2.0 Community Seed and `LICENSE-COMMERCIAL.md` notices.
- Re-evaluate Self JSON baselines whenever upstream MCP tool schemas evolve.
- Maintain zero external Python runtime dependencies (`dependencies = []`).
