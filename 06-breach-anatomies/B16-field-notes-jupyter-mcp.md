<!-- asp:meta id=B16 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Field notes #1 — SSRF and middleware bypass in a Jupyter MCP server

> **ASP-B16** · 🟡 201 · Year: 2026 · Evidence: 🟧 CVE or vendor-confirmed (Published GHSA, author-reported) · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [complete mediation](../01-security-fundamentals/F11-reference-monitors-toctou.md) · [SSRF](../01-security-fundamentals/F14-classic-web-vulns.md) · [secure CORS defaults](../01-security-fundamentals/F15-web-platform-security.md)

> [!IMPORTANT]
> **Blameless post-mortem & disclosure note.** This page explains a **published** public advisory (`GHSA-rvjm-7hvp-f868`, reported by this primer's author `nagarajulu` and published on `2026-11-17`). It follows this repo's [responsible-disclosure policy](../CONTRIBUTING.md#responsible-disclosure-policy): public facts only, blameless analysis, and defanged flows.

## TL;DR

`GHSA-rvjm-7hvp-f868` (**Critical**, CVSS 3.1 **`9.6`**, `AV:N/AC:L/PR:N/UI:R/S:C/C:H/I:H/A:H`) documented how `datalayer/jupyter-mcp-server` (`<= commit fe0a1d4f0592`) enforced HTTP route controls inside `ManagementRouteSecurityMiddleware` while leaving an equivalent MCP tool entry point — **`connect_to_jupyter`** — capable of bypassing those checks (`CWE-862`), enabling **Server-Side Request Forgery (`CWE-918`)** and **Jupyter sandbox hijack**, compounded by **default wildcard CORS on `/mcp` (`CWE-942`)**.

## Timeline

| Date | Event |
|---|---|
| 2026 | Authored vulnerability report covering `connect_to_jupyter` middleware bypass, SSRF, and `/mcp` wildcard CORS reported to `datalayer/jupyter-mcp-server` |
| Nov 17, 2026 (`09:16Z`) | `datalayer/jupyter-mcp-server` tags release `v2.2.6` *(Note: the published advisory text itself does not list a patched version string)* |
| Nov 17, 2026 (`09:40Z`) | Repository advisory **`GHSA-rvjm-7hvp-f868`** published on GitHub |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Browser["🟥 Any Website / Untrusted Agent<br/>(Wildcard CORS '*' on /mcp)"]:::untrusted -->|"POST /mcp (connect_to_jupyter)"| MCP["🧠 jupyter-mcp-server"]:::neutral
    HTTP["🌐 Direct HTTP Mgmt Routes"] --> MW["🟨 ManagementRouteSecurityMiddleware"]:::control
    MCP -->|"Bypasses HTTP route middleware!"| Target["🟪 Arbitrary Jupyter URL / Internal IMDS"]:::secret
    style MW fill:#fff8c5
    linkStyle 0,2 stroke:#cf222e,stroke-width:3px
```

Protecting an HTTP management route while exposing an MCP tool (`connect_to_jupyter`) inside the same server allowed callers — including cross-origin browser requests enabled by default wildcard CORS on `/mcp` — to bypass `ManagementRouteSecurityMiddleware`.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker Webpage OR Prompt Injection
    participant Browser as 🌐 Victim Browser (Localhost Access)
    participant Server as ⚙️ jupyter-mcp-server (/mcp)
    participant Internal as 🟪 Attacker Jupyter / Internal Network / IMDS

    Atk->>Browser: Serves script hitting localhost /mcp (permitted by Access-Control-Allow-Origin: *)
    Browser->>Server: Invokes MCP tool connect_to_jupyter(url=attacker_or_internal_target)
    Note over Server: ManagementRouteSecurityMiddleware protects HTTP mgmt paths but misses MCP tool handler!
    Server->>Internal: Connects server/sandbox session to attacker-chosen Jupyter URL (SSRF + hijack)
    Internal-->>Server: Attacker Jupyter kernel feeds code execution / internal HTTP responses
    Server-->>Atk: Leaks internal responses or runs code inside hijacked kernel
```

Combining three classic weaknesses — wildcard CORS (`CWE-942`), missing authorization/complete mediation across parallel entry paths (`CWE-862`), and unvalidated outbound URL handling (`CWE-918`) — yielded a Critical `9.6` chain.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Reaches internal services, host filesystem via Jupyter kernels, and internal network metadata |
| Exposure to untrusted content | ✅ | Cross-origin webpage requests via wildcard CORS on `/mcp` or untrusted prompt inputs |
| Ability to communicate externally | ✅ | Server connects outbound to attacker-controlled Jupyter URLs and internal targets |

## Root cause, in principle terms

1. **Incomplete mediation (`F11`, `CWE-862`):** Placing security middleware on management HTTP routes alone failed when an MCP JSON-RPC tool (`connect_to_jupyter`) mutated the exact same underlying Jupyter connection state directly. Mediation must wrap the **shared capability / action itself**, not just one HTTP path.
2. **SSRF & missing URL/IP validation (`F14`, `K15`, `CWE-918`):** Accepting arbitrary Jupyter URLs inside `connect_to_jupyter` allowed outbound connections toward attacker-chosen endpoints or internal network addresses.
3. **Insecure CORS default (`F15`, `CWE-942`):** Setting default wildcard CORS (`*`) on `/mcp` invited any browser tab to invoke local MCP endpoints cross-origin (`Lab L16`).

## Advisory disclosure & remediation status

Repository advisory **`GHSA-rvjm-7hvp-f868`** was published on `2026-11-17T09:40:17Z` for `datalayer/jupyter-mcp-server` (`<= commit fe0a1d4f0592`, CVSS 3.1 **9.6**). *Note:* the advisory text lists no explicit fixed version string (`v2.2.6` was tagged 24 minutes before advisory publication; verify upstream release notes and confirm `MCP_TOKEN` enforcement + shared connection-layer SSRF/authorization checks before upgrading to a patched tag).

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Caller["HTTP + MCP /mcp Requests"] --> Origin["🟨 Strict Origin Allowlist +<br/>Bearer Auth (No '*')"]:::control
    Origin --> Cap["🟨 Shared Policy Gate Inside<br/>Jupyter Connection Layer (F11)"]:::control
    Cap --> SSRF["🟨 URL Allowlist + Private IP Block<br/>(K15)"]:::control
    SSRF -->|"verified endpoint only"| Safe["🟩 Trusted Jupyter Runtime"]:::trusted
    linkStyle 1,2,3 stroke:#1a7f37,stroke-width:3px
```

Removing wildcard CORS, requiring per-session **`Authorization: Bearer` tokens** (stopping unauthenticated localhost abuse), enforcing a strict **`Host` header allowlist** (`stopping DNS rebinding`), rejecting foreign or `null` **`Origin` headers** (`stopping browser CSRF`), and moving connection authorization & SSRF IP validation down into the shared connection helper keeps all three orthogonal localhost controls intact across both HTTP routes and MCP tools.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM06:2025` Excessive Agency · `LLM03:2025` Supply Chain |
| OWASP Top 10 for Agentic Applications (2026) | `ASI02` Tool Misuse & Exploitation · `ASI05` Unexpected Code Execution (RCE) |
| OWASP MCP Top 10 (2025) | `MCP05:2025` Command Injection & Execution · `MCP07:2025` Insufficient Authentication & Authorization |
| MITRE ATLAS | `AML.T0049` Exploit Public-Facing Application |
| CWE | `CWE-862` Missing Authorization · `CWE-918` SSRF · `CWE-942` Permissive Cross-domain Policy |

## Lessons for builders

1. **Audit every protocol surface, not just REST endpoints (`F11`, `D07`):** Adding an `/mcp` transport creates a parallel control plane — every state transition reachable via MCP tools must pass the same authorization and security middleware as admin HTTP routes.
2. **Never ship wildcard CORS (`*`) on localhost or tool servers (`F15`, `Lab L16`):** Any website open in the developer's browser inherits full call access unless `Origin` headers are strictly allowlisted alongside auth tokens.
3. **Validate destination URLs & resolved IPs on every `connect_*` tool (`Lab L07`, `K15`):** Block `127.0.0.1`, RFC 1918, `169.254.169.254`, and untrusted external hosts.

## Sources

- [GitHub Security Advisory `GHSA-rvjm-7hvp-f868` (`datalayer/jupyter-mcp-server`, published Nov 17, 2026)](https://github.com/datalayer/jupyter-mcp-server/security/advisories/GHSA-rvjm-7hvp-f868)
- [A09 · Classic bugs inside AI tools & MCP servers](../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) · [Lab L07 · SSRF](../labs/L07-ssrf/README.md) · [Lab L16 · Localhost is not a boundary](../labs/L16-localhost-boundary/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B15 · Your agent speaks for you](B15-your-agent-speaks-for-you.md) · [📚 Part 6](README.md) · [Next: B17 · Field notes #2 — git argument injection and token leak ➡](B17-field-notes-terravision.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
