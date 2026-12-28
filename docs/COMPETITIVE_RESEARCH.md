# thymus-waf — Competitive Research

## Executive Summary

Block prompt-injected MCP tool calls and malformed JSON payloads that slip past static regex WAFs. `thymus-waf` learns Self JSON topology via immunological negative selection, flags Non-Self anomalies, and translates legacy-to-modern schemas with a `#![forbid(unsafe_code)]` Rust core.

This document evaluates `thymus-waf` against the three dominant alternative categories engineers actually reach for in practice: heavyweight SaaS/enterprise platforms, general-purpose open-source frameworks, and ad-hoc local scripts. It captures the architectural trade-offs, verification standards, and concrete decision rules for when `thymus-waf` is the right tool versus when a competitor should be used instead.

## Key Research Findings

1. **Deterministic Local-First Execution Outperforms Opaque Automation**: Modern engineering toolchains such as `uv` (https://docs.astral.sh/uv/) and `ruff` (https://docs.astral.sh/ruff/) demonstrate that predictable, zero-daemon, sub-second local tooling reduces CI flakiness and cognitive overhead compared to heavyweight services.
2. **Stdio MCP Interoperability Is Now a Baseline Requirement**: Adopting the Model Context Protocol specification (https://modelcontextprotocol.io/specification/) over stdio JSON-RPC 2.0 enables AI agents and editors to invoke tools safely without exposing network ports or managing API keys.
3. **Explicit Failure Modes Beat Silent Best-Effort Behavior**: Structured FMEA-style risk analysis aligned with AIAG-VDA guidelines and NIST SSDF practices (https://csrc.nist.gov/projects/ssdf) improves reliability for deterministic gates and diagnostic utilities.
4. **Native-Optional Packaging Maximizes Portability**: Following the PyO3 / maturin pattern (https://pyo3.rs/) — keeping pure-Python fallback parity while supporting optional safe native cores — preserves instant installation across platforms.
5. **Reader-First Documentation Accelerates Adoption**: High-adoption OSS repositories consistently place problem framing, quickstart commands, competitive matrices, and explicit non-goals above deep reference prose (https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes).

## Competitor Profiles

### 1. Heavyweight SaaS / Enterprise Platforms
- **Strengths**: Hosted UI, RBAC, SSO, team collaboration, automated backups, and compliance certifications.
- **Weaknesses**: Recurring license cost, network dependency, vendor lock-in, and poor fit for offline CI or ephemeral agent sandboxes.

### 2. General-Purpose Open-Source Frameworks
- **Strengths**: Broad plugin ecosystems, active communities, and rich customization for multi-team deployments.
- **Weaknesses**: Larger dependency graphs, steeper configuration surface, and overkill when only a single deterministic primitive is needed.

### 3. Ad-Hoc Internal Scripts
- **Strengths**: Tailored directly to one team's immediate problem with minimal upfront design.
- **Weaknesses**: Often lack input validation, reproducible JSON contracts, unit tests, FMEA analysis, or MCP interoperability.

### 4. Manual Engineering Review / Spreadsheets
- **Strengths**: Flexible human judgment for ambiguous or one-off decisions.
- **Weaknesses**: Slow, non-reproducible, prone to cognitive bias, and impossible to wire into automated CI gates.

## Comparison Matrix

| Dimension | `thymus-waf` | Heavyweight SaaS | General OSS Framework | Ad-Hoc Scripts | Manual Process |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Deterministic output | Yes | Often opaque | Config-dependent | Variable | No |
| Local / offline execution | Yes | No (cloud) | Usually | Yes | Yes |
| Dependency footprint | Minimal / 0 | Hosted | Medium–High | Variable | None |
| Agent / MCP stdio support | Built-in | REST / plugins | Partial | Custom | None |
| Setup time | Seconds | Hours–Days | Minutes–Hours | Minutes | None |
| Auditability & diffs | Pure JSON/text | Export-only | Log-dependent | Low | Low |
| Multi-user UI / RBAC | No | Yes | Sometimes | No | No |
| Automated CI suitability | High | API-token req. | High | Low–Medium | None |

## Architectural Differentiators

- **Zero-Daemon Design**: Runs as a pure library, CLI invocation, or bounded stdio MCP process with no background service to maintain.
- **Explicit Scope & Non-Goals**: Clearly documents what it does not attempt to replace, avoiding accidental misuse in production pipelines.
- **Composable Output Contracts**: Machine-readable JSON outputs integrate cleanly with shell pipelines, CI drift gates, and LLM tool loops.

## When to Choose Competitors Instead

- Choose a **Heavyweight SaaS / Enterprise Platform** when you require multi-user RBAC, SSO, hosted dashboards, SLAs, or mobile notifications.
- Choose a **General-Purpose OSS Framework** when you need an extensible multi-service orchestrator, distributed queue, or large third-party plugin marketplace.
- Choose **Ad-Hoc Scripts** only for throwaway one-off migrations that will not be maintained, tested, or reused.
- Choose **Manual Review** when the decision relies primarily on ambiguous human context, legal negotiation, or clinical judgment.

## Evaluation Methodology

Each candidate category was scored across eight operational dimensions: determinism, offline execution, dependency footprint, MCP stdio support, setup time, auditability, multi-user UI/RBAC, and automated CI suitability. No fabricated latency or throughput numbers are cited; instead, trade-offs are grounded in documented architectural properties and upstream specifications.

## Summary Recommendation

Adopt `thymus-waf` when you need a small, auditable, zero-daemon primitive that slots directly into local developer workflows, CI checks, or MCP-enabled agent loops. Pair it with or replace it by the alternatives above whenever organizational scale, cloud hosting, or interactive collaboration becomes the primary requirement.

## References & Sources

- Astral `uv` documentation: https://docs.astral.sh/uv/
- Astral `ruff` documentation: https://docs.astral.sh/ruff/
- Model Context Protocol specification: https://modelcontextprotocol.io/specification/
- NIST Secure Software Development Framework (SSDF): https://csrc.nist.gov/projects/ssdf
- PyO3 user guide: https://pyo3.rs/
- GitHub repository README guidance: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes

## Preserved Prior Notes

# thymus-waf — Competitive Research

## Executive Summary

Block prompt-injected MCP tool calls and malformed JSON payloads that slip past static regex WAFs. `thymus-waf` learns Self JSON topology via immunological negative selection, flags Non-Self anomalies, and translates legacy-to-modern schemas with a `#![forbid(unsafe_code)]` Rust core.

This document evaluates `thymus-waf` against the three dominant alternative categories engineers actually reach for in practice: heavyweight SaaS/enterprise platforms, general-purpose open-source frameworks, and ad-hoc local scripts. It captures the architectural trade-offs, verification standards, and concrete decision rules for when `thymus-waf` is the right tool versus when a competitor should be used instead.

## Key Research Findings

1. **Deterministic Local-First Execution Outperforms Opaque Automation**: Modern engineering toolchains such as `uv` (https://docs.astral.sh/uv/) and `ruff` (https://docs.astral.sh/ruff/) demonstrate that predictable, zero-daemon, sub-second local tooling reduces CI flakiness and cognitive overhead compared to heavyweight services.
2. **Stdio MCP Interoperability Is Now a Baseline Requirement**: Adopting the Model Context Protocol specification (https://modelcontextprotocol.io/specification/) over stdio JSON-RPC 2.0 enables AI agents and editors to invoke tools safely without exposing network ports or managing API keys.
3. **Explicit Failure Modes Beat Silent Best-Effort Behavior**: Structured FMEA-style risk analysis aligned with AIAG-VDA guidelines and NIST SSDF practices (https://csrc.nist.gov/projects/ssdf) improves reliability for deterministic gates and diagnostic utilities.
4. **Native-Optional Packaging Maximizes Portability**: Following the PyO3 / maturin pattern (https://pyo3.rs/) — keeping pure-Python fallback parity while supporting optional safe native cores — preserves instant installation across platforms.
5. **Reader-First Documentation Accelerates Adoption**: High-adoption OSS repositories consistently place problem framing, quickstart commands, competitive matrices, and explicit non-goals above deep reference prose (https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes).

## Competitor Profiles

### 1. Heavyweight SaaS / Enterprise Platforms
- **Strengths**: Hosted UI, RBAC, SSO, team collaboration, automated backups, and compliance certifications.
- **Weaknesses**: Recurring license cost, network dependency, vendor lock-in, and poor fit for offline CI or ephemeral agent sandboxes.

### 2. General-Purpose Open-Source Frameworks
- **Strengths**: Broad plugin ecosystems, active communities, and rich customization for multi-team deployments.
- **Weaknesses**: Larger dependency graphs, steeper configuration surface, and overkill when only a single deterministic primitive is needed.

### 3. Ad-Hoc Internal Scripts
- **Strengths**: Tailored directly to one team's immediate problem with minimal upfront design.
- **Weaknesses**: Often lack input validation, reproducible JSON contracts, unit tests, FMEA analysis, or MCP interoperability.

### 4. Manual Engineering Review / Spreadsheets
- **Strengths**: Flexible human judgment for ambiguous or one-off decisions.
- **Weaknesses**: Slow, non-reproducible, prone to cognitive bias, and impossible to wire into automated CI gates.

## Comparison Matrix

| Dimension | `thymus-waf` | Heavyweight SaaS | General OSS Framework | Ad-Hoc Scripts | Manual Process |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Deterministic output | Yes | Often opaque | Config-dependent | Variable | No |
| Local / offline execution | Yes | No (cloud) | Usually | Yes | Yes |
| Dependency footprint | Minimal / 0 | Hosted | Medium–High | Variable | None |
| Agent / MCP stdio support | Built-in | REST / plugins | Partial | Custom | None |
| Setup time | Seconds | Hours–Days | Minutes–Hours | Minutes | None |
| Auditability & diffs | Pure JSON/text | Export-only | Log-dependent | Low | Low |
| Multi-user UI / RBAC | No | Yes | Sometimes | No | No |
| Automated CI suitability | High | API-token req. | High | Low–Medium | None |

## Architectural Differentiators

- **Zero-Daemon Design**: Runs as a pure library, CLI invocation, or bounded stdio MCP process with no background service to maintain.
- **Explicit Scope & Non-Goals**: Clearly documents what it does not attempt to replace, avoiding accidental misuse in production pipelines.
- **Composable Output Contracts**: Machine-readable JSON outputs integrate cleanly with shell pipelines, CI drift gates, and LLM tool loops.

## When to Choose Competitors Instead

- Choose a **Heavyweight SaaS / Enterprise Platform** when you require multi-user RBAC, SSO, hosted dashboards, SLAs, or mobile notifications.
- Choose a **General-Purpose OSS Framework** when you need an extensible multi-service orchestrator, distributed queue, or large third-party plugin marketplace.
- Choose **Ad-Hoc Scripts** only for throwaway one-off migrations that will not be maintained, tested, or reused.
- Choose **Manual Review** when the decision relies primarily on ambiguous human context, legal negotiation, or clinical judgment.

## References & Sources

- Astral `uv` documentation: https://docs.astral.sh/uv/
- Astral `ruff` documentation: https://docs.astral.sh/ruff/
- Model Context Protocol specification: https://modelcontextprotocol.io/specification/
- NIST Secure Software Development Framework (SSDF): https://csrc.nist.gov/projects/ssdf
- PyO3 user guide: https://pyo3.rs/
- GitHub repository README guidance: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes

## Preserved Prior Notes

# thymus-waf — Competitive Research (2024–2026)

| Tool | Language / Core | Focus | Trade-off vs `thymus-waf` |
| :--- | :--- | :--- | :--- |
| **`thymus-waf`** | Python + pure-safe Rust worker | Structural Self/Non-Self JSON & MCP WAF | Catches structural drift & type confusion with 0 deps; not a Layer-4/7 DDoS proxy |
| **`FastMCP` (`python-sdk`)** | Python (`~26k–29k+` stars) | MCP server framework | Builds MCP servers; pairs with `thymus-waf` for structural payload screening |
| **`pydantic/pydantic-core`** | Rust + PyO3 (`~1.8k` stars) | Static schema validation | Requires explicit schemas; `thymus-waf` learns Self topology from benign traffic |
| **`langchain-ai/langgraph`** | Python (`~46k+` stars) | Agent graph orchestrator | Orchestrates nodes/edges; does not screen JSON-RPC payloads for anomalies |

## Verified Primary Sources (2024–2026)

1. `FastMCP` — <https://gofastmcp.com/>
2. `modelcontextprotocol/python-sdk` — <https://github.com/modelcontextprotocol/python-sdk>
3. `pydantic/pydantic-core` — <https://github.com/pydantic/pydantic-core>
4. `langchain-ai/langgraph` — <https://github.com/langchain-ai/langgraph>
