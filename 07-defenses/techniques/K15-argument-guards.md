<!-- asp:meta id=K15 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Argument guards & schema validation

> **ASP-K15** · 🟡 201 · Family: validation · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Even when the model is *allowed* to call a tool — `read_file`, `fetch_url`, `run_query`, or `git_diff` — an indirect injection or hallucination can stuff **poisoned arguments** inside it (`../.ssh/id_rsa`, `http://169.254.169.254`, `COMMIT; DROP TABLE`, or `--output=/etc/cron.d/pwn`). **Argument guards** canonicalize each argument first (`F13`) and run **sink-specific deterministic validation** right before calling the OS, filesystem, socket, or database (`A09`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Arg["🟥 Tool Call Arguments<br/>url · path · sql · git_ref"]:::untrusted --> Schema["1 · Strict JSON Schema +<br/>Protected-Path Blocklist"]:::control
    Schema --> Can["2 · Sink-Specific Guard<br/>realpath() + is_relative_to() · DNS IP pin<br/>SQL AST parser · argv '--' delimiter"]:::control
    Can -->|"Valid canonical input"| Sink["🟩 Safe Sink Execution"]:::trusted
    Can -->|"Symlink · Private IP · Write SQL · Flag"| Deny["🛡️ Reject Argument"]:::untrusted
    linkStyle 2 stroke:#1a7f37,stroke-width:2px
    linkStyle 3 stroke:#cf222e,stroke-width:3px
```

Validating canonicalized arguments per sink type right before system calls stops CWE Top 25 tool exploits (`A09`) regardless of how attackers craft prompt inputs.

## How it works

### Five canonical argument guards every MCP & tool author needs (`F13`, `F14`, `A09`)

| Sink tool | Attack to stop | Exact deterministic guard pattern | Lab practice |
|---|---|---|---|
| **HTTP `fetch_url(url)` (`SSRF`)** | Cloud IMDS (`169.254.169.254`), `127.0.0.1`, non-canonical literals (`127.1`, `0177.0.0.1`, `2130706433`), IPv6 zones (`%eth0`), `0.0.0.0/8`, CGNAT `100.64.0.0/10`, multicast (`224.0.0.0/4`), NAT64 (`64:ff9b::/96`) & transition CIDRs (`::/96`, `2002::/16`, `2001::/32`), DNS rebinding (`F15`, `B16`) | Default **`https` only** (explicit `http` allowlist exceptions only for trusted local broker sidecars, `K18`); normalize trailing-dot hostnames (`rstrip(".")`) and **reject raw/non-canonical IP literals & zone IDs (`%`)**; resolve DNS once, unwrap `ip.ipv4_mapped` recursively, verify `ip.is_global and not (...)` **plus** explicit CIDR denies (`100.64.0.0/10` pre-Python-`3.12.4` `CVE-2024-4032`, `0.0.0.0/8`, NAT64 `64:ff9b::/96`, `64:ff9b:1::/48`, `::/96`, `2002::/16`, `2001::/32`); disable `3xx` redirects, and **pin the validated IP at socket connect while preserving original `Host` and TLS `server_hostname` SNI** (`never verify=False`; `use IMDSv2`) | [Lab L07 · SSRF](../../labs/L07-ssrf/README.md) |
| **File `read/write_file(path)` (`CWE-22`, `CWE-59`)** | `../`, prefix overlap (`/safe_secret`), symlink races (`CVE-2025-53109`), case-insensitive `.VSCODE`/`.Env` config edits (`B05`) | Prevent symlink TOCTOU using fd-anchored resolution (**Linux `openat2` with `RESOLVE_BENEATH \| RESOLVE_NO_SYMLINKS` or iterative `openat(..., O_NOFOLLOW \| O_DIRECTORY)`** — note bare `O_NOFOLLOW` checks only the final path segment!), verify `realpath()` + `is_relative_to(workspace_root)`, and apply **case-insensitive path-segment matching** to deny `.vscode`/`.cursor`/`.claude`/`.git/hooks`/`.env*` on macOS/Windows | [Lab L08 · Path traversal](../../labs/L08-path-traversal/README.md) & [L13](../../labs/L13-config-self-modification/README.md) |
| **SQL `query(sql)` (`CWE-89`)** | Stacked statements (`COMMIT; ...`), DDL/DML writes (`Datadog` Postgres MCP) | Parse SQL with a real SQL AST parser (`single SELECT statement only`), reject comments/multiple statements, **AND** execute over a genuine read-only DB role (`authorizer` in SQLite) | [Lab L09 · Read-only SQL](../../labs/L09-readonly-sql/README.md) |
| **CLI / Git tools (`CWE-78`, `CWE-88`)** | Shell `;`/`&&` chains (`B10`) or `--output=` flags (`CVE-2025-68144`, `B17`) | Never pass `shell=True`; reject arguments starting with `-` (or place `--` end-of-options strictly before user/AI strings) | [B10](../../06-breach-anatomies/B10-gemini-cli-allowlist-bypass.md) · [B17](../../06-breach-anatomies/B17-field-notes-terravision.md) |
| **Custom JSON / Configs (`CWE-502`)** | Unescaped object hydration keys (`"lc"`, `CVE-2025-68664`) or extra LLM fields (`CVE-2026-18733`) | `additionalProperties: false` / Pydantic `extra="forbid"`; strip/escape internal serializer keys (`B12`); **return sanitized field-name hints only on `ValidationError` (`never leak stack traces or internal secrets`) and trip a `K23` consecutive malformed-arg breaker (`<= 3` retries, `X09`)** | [B12](../../06-breach-anatomies/B12-deserialization-never-died.md) |

### Webhook ingress & context-truncation invariants (`X09`)

- **Inbound webhook verification (`B06`, `S03`):** For webhook-triggered agent runs, authenticate the **raw request bytes** via constant-time HMAC/Ed25519 signature checks (`comparing encoded lengths before hmac.compare_digest` / `timingSafeEqual`), enforce tight timestamp skew bounds (`<= 5 min`), and persist unique `delivery_id` / nonce deduplication before spawning a session.
- **Sanitized validation errors + circuit breaker (`K23`):** On schema rejection, return only sanitized failing field names (`invalid arguments: path`) cleanly back to the model and terminate the session after `<= 3` consecutive invalid-argument calls (`X09`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Classic MCP/tool exploitation (`A09`: `43%` cmdi, `30%` SSRF, `22%` path traversal from Equixly audit), prefix/symlink escapes (`CVE-2025-53109`/`53110`), git `--output=` overwrites (`CVE-2025-68144`), and self-config edits (`CVE-2025-53773`) | Semantic misuse within **valid** argument ranges (e.g., exfiltrating secrets to an allowed external SaaS domain unless paired with taint tracking `K13` / `D04`) |
| Naive `startswith("SELECT")` bypasses (`Lab L09`) and `startswith("/safe")` folder prefix bypasses (`CVE-2025-53110`) | Prompt injection inside returned fetched pages (`A02`: requires pairing with `D04` / `K01` / `K13`) |

## Costs & trade-offs

- **Zero LLM cost & zero utility loss for valid usage:** Pure standard-library checks (`pathlib`, `ipaddress`, SQL parser, strict Pydantic schemas) add negligible latency and turn ambiguous string bugs into explicit hard failures.
- **Maintenance rule:** Put argument validation inside the **tool wrapper itself** (shared across HTTP and MCP routes, avoiding `B16` middleware bypasses), not scattered across callers.

## Where it comes from

- **Classic standards:** OWASP Input Validation Cheat Sheet & CWE Top 25 mitigations (`F13`, `F14`).
- **AI/MCP empirical basis:** Equixly (*"MCP Servers: The New Security Nightmare"*, Mar 2025), Cymulate (*EscapeRoute*, `CVE-2025-53109`/`53110`), Datadog Security Labs (*PostgreSQL MCP SQLi*), and NVD/GHSA advisories (`CVE-2025-68144`, `CVE-2026-27825`/`27826`, `GHSA-rvjm-7hvp-f868`, `GHSA-m7rc-5c8j-747x`).

## Related techniques

- [F13 · Input validation, output encoding & canonicalization](../../01-security-fundamentals/F13-validation-encoding-canonicalization.md) · [F14 · Classic web vulnerabilities](../../01-security-fundamentals/F14-classic-web-vulns.md)
- [A09 · Classic bugs inside AI tools & MCP servers](../../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) · [K14 · Policy engines](K14-policy-engines.md) · [X09 · SDK & framework security cookbook](../../09-practice/sdk-security-cookbook.md)
- [Lab L07 · SSRF](../../labs/L07-ssrf/README.md) · [Lab L08 · Path traversal](../../labs/L08-path-traversal/README.md) · [Lab L09 · Read-only SQL](../../labs/L09-readonly-sql/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K14 · Deterministic policy engines at the tool boundary](K14-policy-engines.md) · [📚 Part 7B](README.md) · [Next: K16 · Tool-definition pinning & signing ➡](K16-tool-definition-pinning.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
