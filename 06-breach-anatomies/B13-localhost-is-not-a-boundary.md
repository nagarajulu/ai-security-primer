<!-- asp:meta id=B13 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Localhost is not a boundary

> **ASP-B13** · 🟡 201 · Year: 2023–2026 · Evidence: 🟥 Exploited in the wild (ShadowRay, OpenClaw) · 🟧 CVE or vendor-confirmed (Probllama, MCP Inspector) · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [secure defaults & authentication](../01-security-fundamentals/F07-authentication.md) · [browser same-origin & loopback isolation](../01-security-fundamentals/F15-web-platform-security.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how publicly disclosed issues worked so engineers can learn from them. It is based only on public sources, and every payload is defanged.

## TL;DR

Across four major waves — **ShadowRay (`CVE-2023-48022`)**, **Probllama (`CVE-2024-37032`)**, **Anthropic MCP Inspector (`CVE-2025-49596`)**, and **OpenClaw (`CVE-2026-25253`)** — AI tooling shipped **unauthenticated HTTP/WebSocket control planes assuming "it only runs locally or inside dev."** Both assumptions collapsed immediately: thousands of servers landed on `0.0.0.0`, while browser tabs drove unauthenticated `127.0.0.1` ports directly via cross-origin requests, `0.0.0.0`-day, and WebSocket token theft. Never skip **bearer auth, exact `Host`/`Origin` checks (`F15`, [`Lab L16`](../labs/L16-localhost-boundary/README.md)), and Unix domain sockets**.

## Timeline

| Date | Incident / Event |
|---|---|
| Sep 5, 2023 | First evidence of active **ShadowRay** exploitation (`CVE-2023-48022`, disclosed Mar 2024; vendor-disputed) |
| May–Jun 2024 | **Probllama** Ollama path-traversal RCE disclosed (`CVE-2024-37032`, fixed in `0.1.34`) |
| Jun 13, 2025 | **MCP Inspector** unauthenticated proxy RCE published (`CVE-2025-49596`, fixed in `0.14.1`) |
| Jan 30 – Feb 1, 2026 | **OpenClaw** 1-click WebSocket gateway RCE patched (`2026.1.29`, `CVE-2026-25253`, `GHSA-g8p2-7wf7-98mq`) |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Tab["🌐 Any Untrusted Browser Tab"]:::attacker -->|"Cross-origin / 0.0.0.0-day / WS<br/>to 127.0.0.1:6277 or gatewayUrl"| Gate["🟨 Origin + Host Allowlist +<br/>Constant-Time Token Auth (L16)"]:::control
    Scan["🌐 Public Internet Scanner"]:::attacker -->|"0.0.0.0 exposed cluster / gateway"| Dev["⚙️ Unauthenticated AI Service<br/>(Ray / Ollama / Inspector / OpenClaw)"]:::untrusted
    Gate -->|"Without gate: local shell / secrets"| Host["🟪 Workstation Keys & Cloud Creds"]:::secret
    Gate -->|"Authenticated local CLI only"| OK["🟩 Safe Developer Tool"]:::trusted
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

## 2 · Attack sequence (`MCP Inspector` & `OpenClaw` browser-to-localhost drive-by)

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 🟩 Developer Running Local AI Tool
    participant Site as ⬛ Malicious Website Tab
    participant Tool as ⚙️ Local AI Proxy / Control UI

    Dev->>Site: Opens arbitrary webpage in browser
    alt MCP Inspector (CVE-2025-49596)
        Site->>Tool: Browser sends HTTP/SSE command to 0.0.0.0/127.0.0.1 port 6277
        Note over Tool: Proxy (<0.14.1) lacks auth and Origin check - spawns attacker command locally
    else OpenClaw Control UI (CVE-2026-25253)
        Site->>Tool: Opens Control UI link carrying attacker gatewayUrl query parameter
        Tool-->>Site: UI auto-connects WebSocket and leaks gateway auth token to attacker
        Note over Tool: Attacker connects back with stolen token to disable sandbox & execute RCE
    end
```

## Side-by-side comparison

| Vulnerability | Exposure pattern | Fix / remediation |
|---|---|---|
| **ShadowRay (`CVE-2023-48022`)** | Unauthenticated Anyscale Ray Jobs API listening on networks *(vendor disputed; argued non-default / doc guidance)* | Enable network firewalling, TLS + auth proxies; never bind job submission unauthenticated |
| **Probllama (`CVE-2024-37032`)** | Unauthenticated Ollama HTTP API + path traversal -> `/etc/ld.so.preload` arbitrary library load | Fixed in Ollama **`0.1.34`**; isolate inference API behind authenticated gateway |
| **MCP Inspector (`CVE-2025-49596`, CVSS `9.4`)** | Inspector client/proxy (port `6277`) lacked authentication between UI and local command runner; triggered via `0.0.0.0`-day / DNS rebinding | Fixed in **`0.14.1`** with session auth token + explicit `Host` / `Origin` verification |
| **OpenClaw (`CVE-2026-25253`, CVSS `8.8`)** | Control UI auto-connected WebSocket to unvalidated `?gatewayUrl=...`, leaking auth token; Censys saw ~1,000 → `21,000+` internet-exposed gateways in late Jan 2026 | Fixed in **`2026.1.29`** validating `gatewayUrl` & WebSocket Origin safely |

## Lethal-trifecta / trust check

Why does "dev server on localhost" defeat developer intuition? Because the **web browser sits inside the loopback trust zone** (`F15`). Any website running in a browser tab can send forged requests toward `127.0.0.1` or `0.0.0.0`, read permissive unauthenticated `ACAO: *` replies (`GHSA-rvjm-7hvp-f868`) — or authenticated responses whenever a server naively reflects arbitrary `Origin` headers alongside `Access-Control-Allow-Credentials: true` — or trick web UIs via query parameters (`gatewayUrl`) into pushing credentials out. Validate `Host`, strict `Origin` (rejecting `Sec-Fetch-Site: cross-site`), `Access-Control-Allow-Headers` on preflights, and cryptographic Bearer auth (`Lab L16`).

## Root cause, in principle terms

1. **Network-location security fallacy (`F15`, `A17`):** Treating `127.0.0.1` or "developer-only server" as a substitute for cryptographic authentication (`F07`).
2. **Missing browser threat-model controls:** Accepting arbitrary `Host` headers (DNS rebinding), arbitrary `Origin` headers (cross-site requests), and wildcard `CORS *` responses on privileged local tooling (`L16`).
3. **Zero-friction defaults drifting into production:** Research/dev defaults copied straight into cloud VMs exposed Ray, Ollama, and agent gateways on public `0.0.0.0` interfaces.

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Req["🟥 HTTP / WebSocket Request"]:::untrusted --> Guard["🟨 Check 1: Host == 127.0.0.1:port<br/>Check 2: Exact Origin Match<br/>Check 3: Bearer Session Token (L16)"]:::control
    Guard -->|"Fail any check -> 403 / 401"| Deny["🛑 Blocked Safely"]:::trusted
    Guard -->|"All pass (or Unix socket 0600)"| Exec["🟩 Authorized Local Call"]:::trusted
```

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for Agentic Applications (2026) | `ASI05` Unexpected Code Execution |
| OWASP MCP Top 10 (2025) | `MCP01:2025` Token Mismanagement · `MCP07:2025` Insufficient Auth |
| CWE | `CWE-306` Missing Authentication · `CWE-346` Origin Validation Error · `CWE-352` CSRF |

## Lessons for builders

1. **Always enforce token + `Host` + `Origin` checks on local HTTP/WebSocket tools (`Lab L16`):** Treat `127.0.0.1` servers as hostile-accessible unless proven otherwise with a high-entropy per-session token compared via `hmac.compare_digest` (`F15`).
2. **Prefer Unix domain sockets (`0600`) for desktop MCP transports (`D07`):** Browsers cannot speak to local Unix sockets at all, cutting off cross-origin drive-by and `0.0.0.0`-day classes entirely.
3. **Never ship unauthenticated `0.0.0.0` listeners by default (`A17`):** Require explicit operator opt-in and mTLS/OIDC gateways before exposing cluster inference or agent ports beyond loopback.

## Sources

- [Oligo Security, *ShadowRay: AI Workloads Actively Exploited (`CVE-2023-48022`)*](https://www.oligo.security/blog/shadowray-attack-ai-workloads-actively-exploited-in-the-wild), Mar 2024
- [Wiz Research, *Probllama: Ollama Vulnerability (`CVE-2024-37032`)*](https://www.wiz.io/blog/probllama-ollama-vulnerability-cve-2024-37032), Jun 2024
- [Oligo Security, *Critical RCE in Anthropic MCP Inspector (`CVE-2025-49596`)*](https://www.oligo.security/blog/critical-rce-vulnerability-in-anthropic-mcp-inspector-cve-2025-49596), Jun 2025
- [GitHub Advisory `GHSA-g8p2-7wf7-98mq`](https://github.com/openclaw/openclaw/security/advisories/GHSA-g8p2-7wf7-98mq) · [Depthfirst write-up (`CVE-2026-25253`)](https://depthfirst.com/post/1-click-rce-to-steal-your-moltbot-data-and-keys) · [Conscia Censys stats](https://conscia.com/blog/the-openclaw-security-crisis/)
- **Practice:** [L16 · Localhost is not a boundary](../labs/L16-localhost-boundary/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B12 · Deserialization never died](B12-deserialization-never-died.md) · [📚 Part 6](README.md) · [Next: B14 · GTG-1002 — an AI-orchestrated espionage campaign ➡](B14-gtg-1002.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
