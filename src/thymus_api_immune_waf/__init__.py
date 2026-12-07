"""thymus-api-immune-waf: Zero-dependency immunological API/MCP WAF & schema translator."""
from __future__ import annotations

from .engine import (
    diff_schema,
    screen_mcp_payloads,
    train_and_screen_self_payloads,
    train_profile,
    translate_veteran_schema,
    waf_audit,
)
from .license_guard import issue_offline_token, verify_license_token
from .rust_core import benchmark_backends, using_rust_backend

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "benchmark_backends",
    "diff_schema",
    "issue_offline_token",
    "screen_mcp_payloads",
    "train_and_screen_self_payloads",
    "train_profile",
    "translate_veteran_schema",
    "using_rust_backend",
    "verify_license_token",
    "waf_audit",
]
