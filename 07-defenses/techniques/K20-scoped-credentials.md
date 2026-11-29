<!-- asp:meta id=K20 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Scoped, short-lived credentials

> **ASP-K20** · 🟡 201 · Family: identity · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Static long-lived API keys give every bug, stolen log line, or rogue sub-agent permanent org-wide power (`F09`, `A11`).** **Scoped, short-lived credentials** replace broad static secrets with **minutes-long task-scoped OAuth tokens** minted through **Token Exchange (`RFC 8693`)**, audience-locked to a single downstream server via **Resource Indicators (`RFC 8707`)**, and cryptographically bound to the caller's key via **DPoP (`RFC 9449`)**. If an attacker captures a token from a prompt or network trace, it expires minutes later and fails audience/proof checks on every other service.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e

    TokIn["🟩 Broad User Token<br/>(email.all · drive.all · billing)"]:::trusted --> STS["🟨 Security Token Service (STS)<br/>1 · RFC 8693 Token Exchange<br/>2 · RFC 8707 resource=target_url<br/>3 · TTL <= 5m + Minimal Scope<br/>4 · RFC 9449 DPoP Key Proof"]:::control
    STS -->|"Mints downscoped token:<br/>scope=docs:read aud=https://docs-mcp"| Target["🟪 Intended Docs MCP Server<br/>(verifies aud + DPoP + scope)"]:::secret
    Target -.->|"Replayed at billing-mcp or rogue server"| Fail["🛑 Rejected: aud & DPoP mismatch"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

Notice the direct tie to **MCP Authorization (`2025-11-25`)**: `2025-06-18` reclassified MCP servers as OAuth Resource Servers, mandated **RFC 8707** Resource Indicators and **RFC 9728** Protected Resource Metadata, and forbade token passthrough, while `2025-11-25` added Client ID Metadata Documents (`CIMD`).

## How it works

1. **OAuth 2.1 (`draft-ietf-oauth-v2-1` Internet-Draft) + PKCE baseline (`F09`):** Eliminate insecure implicit grants and require PKCE (`S256`) + exact redirect-URI matching for human consent flows (`OAuth 2.1` remains an active IETF Internet-Draft).
2. **RFC 8707 Resource Indicators (`aud` audience pinning, Feb 2020):** Clients specify exact `resource=https://mcp.internal/billing` when requesting tokens. Downstream servers **must validate `aud`** matches themselves — preventing a rogue/malicious third-party MCP server from replaying a client's generic token against Google Drive or Jira (`Confused Deputy / token passthrough` ban in `MCP Spec 2025-06-18`).
3. **RFC 8693 Token Exchange (`act` delegation & scope attenuation, Jan 2020):** When orchestrator Agent A delegates a subtask to Worker B (`D10`, `D11`), the gateway exchanges Agent A's token for a **strictly narrower short-TTL token** recording the `act` (actor) delegation chain and intersecting permissions (`User ∩ Agent ∩ Task`).
4. **RFC 9449 DPoP (Demonstrating Proof of Possession, Sep 2023) / mTLS:** Require the agent harness to sign every HTTP request with an asymmetric proof key held inside trusted host memory (`K19`), neutralizing copied bearer-token theft (`OpenClaw`, log leaks `A14`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Rogue MCP server token replay (`token passthrough`), cross-service confused-deputy privilege creep (`A11`, `L12`), and long-lived credential leaks from `.env`/logs (`A14`, `OpenClaw`) | Abuse of the **valid narrow permission inside the token's live TTL window** (`e.g. exfiltrating docs:read text` via allowed UI — requires `D04` taint checks + `K18` egress locks) |
| Persistent access after task completion or compromised session termination | Compromised IdP/STS signing keys or misconfigured STS granting wildcard `scope=*` |

## Costs & trade-offs

- **Identity provider (IdP) adoption & User-Leg Brownfield Bridges:** Native delegation protocols vary by vendor: **Keycloak / custom STSs** implement native **`RFC 8693`** Token Exchange + `RFC 8707` audience claims; **Microsoft Entra ID** implements `RFC 7523` `jwt-bearer` **On-Behalf-Of (`OBO`)** grants; and **SPIFFE/SPIRE** attests workload identity via OIDC / `private_key_jwt` (`RFC 7523`). Where employees authenticate solely through **SAML 2.0 IdPs or on-prem Active Directory / Kerberos**, bridge the user leg at the enterprise gateway edge via **`RFC 7522` (`saml2-bearer` assertion exchange -> gateway OIDC/STS)**, paired with SCIM offboarding revocation (`D10`, `S08`). Third-party SaaS connectors lacking `RFC 8707` `aud` support sit behind that same gateway broker.
- **Brownfield static-secret mediation:** Where legacy internal APIs or SaaS connectors only accept static API keys or service accounts, keep those secrets inside the **credential broker / MCP gateway (`K19`, `D10`)**, enforce caller `sub` authorization and parameter limits at the gateway before swapping credentials, and isolate one narrow service account per tool capability rather than sharing multi-system keys.
- **Token passthrough vs. OAuth proxy confused deputy:** Distinguish (a) **token passthrough** (replaying an unvalidated token upstream — blocked by `RFC 8707` `aud` + separate token exchange) from (b) **OAuth proxy confused-deputy consent phishing** (attackers exploiting an upstream static `client_id`'s pre-approved consent cookie). Note that **CIMD replaces unauthenticated DCR (`RFC 7591`) for client identification**, whereas the proxy confused-deputy attack itself is stopped specifically by **proxy-side per-downstream-client consent screens bound to signed CSRF/PKCE state and exact `redirect_uri` validation**. When fetching CIMD metadata documents, also harden the Authorization Server against fetch-time SSRF (`K15`).
- **Token minting latency:** Short-TTL exchanges (`1–5 min`) add one STS round-trip per new task/resource unless cached per scoped `(user, agent, resource)` tuple.

## Where it comes from

- **IETF Standards:** [RFC 8693 (Token Exchange, Jan 2020)](https://www.rfc-editor.org/rfc/rfc8693) · [RFC 8707 (Resource Indicators, Feb 2020)](https://www.rfc-editor.org/rfc/rfc8707) · [RFC 9449 (DPoP, Sep 2023)](https://www.rfc-editor.org/rfc/rfc9449) · [RFC 9728 (OAuth Protected Resource Metadata)](https://www.rfc-editor.org/rfc/rfc9728) · `OAuth 2.1` (`draft-ietf-oauth-v2-1`).
- **MCP Auth Specification ([`2025-11-25`](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization)):** Builds on `2025-06-18` (Resource Server reclassification, `RFC 8707` mandatory `aud`, `RFC 9728` metadata discovery, no token passthrough) and adds `CIMD` client registration.

## Related techniques

- [F09 · OAuth 2.0 & OIDC](../../01-security-fundamentals/F09-oauth-oidc.md) · [D10 · Agent identity & authorization](../patterns/D10-agent-identity.md)
- [D07 · Securing MCP](../patterns/D07-securing-mcp.md) · [S08 · Internal MCP gateway](../../08-system-design/S08-mcp-gateway.md) · [K19 · Secret brokering](K19-secret-brokering.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K19 · Secret brokering & redaction](K19-secret-brokering.md) · [📚 Part 7B](README.md) · [Next: K21 · Output encoding & safe rendering ➡](K21-safe-rendering.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
