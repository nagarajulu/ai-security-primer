<!-- asp:meta id=F09 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# OAuth 2.x & OIDC for humans and machines

> **ASP-F09** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**OAuth 2.0** lets a user grant an application *scoped* access to an API without sharing their password; **OIDC** adds an ID token proving who logged in. For AI agents and MCP servers, three extensions stop token replay and over-privilege: **RFC 8707 Resource Indicators** (`aud` binding), **RFC 8693 Token Exchange** (scoped delegation), and **RFC 9449 DPoP** (sender-constrained tokens).

## 🧠 Everyday analogy

OAuth is a **valet key** for your car: it starts the engine and opens the driver's door (`scope=drive:valet`), yet refuses to open the trunk or glovebox (`scope=secrets`) and expires in an hour. **RFC 8707 (`aud`)** stamps the exact parking garage's name onto the valet key so another garage cannot reuse it.

## The picture

```mermaid
sequenceDiagram
    autonumber
    actor User as 🟩 User
    participant Client as 🔧 Agent / MCP Client
    participant AS as 🟨 Authorization Server
    participant MCP as 🛡️ MCP Server (Resource)

    User->>Client: Initiates task needing MCP server
    Client->>AS: Auth Request (response_type=code, code_challenge, resource=https://mcp.example)
    User->>AS: Authenticates & consents to narrow scopes
    AS-->>Client: Authorization code
    Client->>AS: Exchange code + PKCE verifier + resource=https://mcp.example
    AS-->>Client: Access token bound to aud=https://mcp.example
    Client->>MCP: Request + Access Token (plus DPoP proof if RFC 9449)
    Note over MCP: Validates signature, scopes, AND aud == self
```

Binding every token request to a specific `resource` (`aud`) ensures an access token minted for one MCP server cannot be replayed by that server against another API.

## How it works

### Key building blocks

| Standard | What it solves | Status / link |
|---|---|---|
| **OAuth 2.0 + PKCE** | Delegated authorization; PKCE stops authorization-code interception | [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749) · [RFC 7636](https://www.rfc-editor.org/rfc/rfc7636) |
| **OAuth 2.1** | Consolidates OAuth 2.0 best practices (requires PKCE, drops implicit/password grants) | IETF Internet-Draft ([`draft-ietf-oauth-v2-1`](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/)) |
| **RFC 8707 (Resource Indicators)** | Client specifies the exact target URI (`resource=...`); server checks `aud` claim matches itself | [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707) |
| **RFC 9728 (Protected Resource Metadata)** | Lets resource servers advertise authorization servers and scopes dynamically (`MCP 2025-06-18+`) | [RFC 9728](https://www.rfc-editor.org/rfc/rfc9728) |
| **RFC 8693 (Token Exchange)** | Exchanges an incoming token for a down-scoped, short-lived downstream token ("on-behalf-of" delegation) | [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693) |
| **RFC 9449 (DPoP)** | Sender-constrains tokens to the client's cryptographic key pair so a stolen token alone cannot be replayed | [RFC 9449](https://www.rfc-editor.org/rfc/rfc9449) |

### Token passthrough vs. RFC 8693 delegation

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    subgraph Bad ["❌ Token Passthrough (Forbidden by MCP spec)"]
        direction LR
        C1["Agent"] -->|"Token for MCP"| M1["Rogue MCP Server"]:::untrusted -->|"replays SAME token!"| API1["Upstream Gmail / GitHub API"]:::untrusted
    end

    subgraph Good ["✅ Audience Binding + Token Exchange"]
        direction LR
        C2["Agent"] -->|"Token (aud=mcp)"| M2["MCP Server"]:::control -->|"validates aud=mcp;<br/>RFC 8693 narrow exchange"| AS2["🟨 Auth Server"]:::control -->|"new narrow token<br/>(aud=api)"| API2["🟩 Target API"]:::trusted
    end
```

Never forward a client's broad OAuth token straight through an MCP server; validate audience binding (`RFC 8707`) and mint narrow downstream tokens (`RFC 8693`) only for authorized operations.

## 🤖 Why it matters for AI

- **MCP Authorization Spec ([`2025-11-25`](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization)):** Builds on the landmark `2025-06-18` revision — which reclassified MCP servers as OAuth Resource Servers, mandated **RFC 8707 Resource Indicators** (`aud`), mandated **RFC 9728** Protected Resource Metadata discovery, and forbade **token passthrough** — and adds Client ID Metadata Documents (`CIMD`) so third-party clients host verifiable HTTPS metadata without unauthenticated **Dynamic Client Registration (DCR, `RFC 7591`)** flooding. However, **CIMD fetch-time SSRF / DNS-rebinding TOCTOU (`F14`, `K15`)** must be prevented on the Authorization Server when retrieving client metadata JSON!
- **Token passthrough vs. OAuth proxy confused deputy:** Do not conflate two distinct MCP OAuth failure modes: **(a) Token passthrough** lets an MCP server replay a client's unvalidated token directly upstream (defeated by `RFC 8707` `aud` checks + `RFC 8693` exchange); **(b) OAuth proxy confused deputy** abuses a multi-tenant static-client MCP proxy's pre-approved upstream consent cookie to trick a user's browser into minting a code for an attacker's session. Note that **CIMD handles client identification/metadata trust**, *not* confused-deputy consent binding: defending an OAuth proxy requires **proxy-enforced per-downstream-client consent interstitials bound to signed CSRF/PKCE state and exact `redirect_uri` validation**. Also avoid unauthenticated open `RFC 7591` DCR `/register` endpoints that let attackers register wildcard/loopback `redirect_uri`s or spoof `client_name` on consent UIs.
- **Multi-agent delegation (`A11`, `A18`):** When User → Orchestrator Agent → Sub-agent calls tools, **RFC 8693 Token Exchange** (or Entra ID `RFC 7523` `jwt-bearer` OBO flows bridged by an STS) preserves *who the human user is* (`act` / `sub`) while **narrowing scopes** at each hop.

## Common misconceptions

- **Misconception:** "OAuth 2.1 is a finalized RFC." **Correction:** OAuth 2.1 is an IETF **Internet-Draft** (`draft-ietf-oauth-v2-1`), even though frameworks like MCP already adopt its profile (PKCE required, no implicit flow).
- **Misconception:** "OAuth handles authentication on its own." **Correction:** OAuth 2.0 is an **authorization** framework (delegated access); **OpenID Connect (OIDC)** sits on top of OAuth 2.0 to provide standardized user authentication (`id_token`).

## ✅ Check yourself

<details><summary>Question 1: Why does the MCP Authorization Spec require RFC 8707 Resource Indicators?</summary>

So every access token is bound via its `aud` claim to a specific MCP server, preventing a malicious or compromised server from replaying the token against other services.

</details>

<details><summary>Question 2: What is "token passthrough" and why is it dangerous in agent/MCP ecosystems?</summary>

Token passthrough means an MCP server accepts an upstream token without verifying `aud` and forwards that same token to downstream APIs — bypassing audience checks and letting a single server exercise mismatched scopes.

</details>

<details><summary>Question 3: How does RFC 9449 (DPoP) raise the bar above standard Bearer tokens?</summary>

Standard Bearer tokens work for *anyone* who steals the string. DPoP binds the token to a client-held private key via signed per-request proofs, making stolen token replay much harder.

</details>

## Further reading

- [RFC 8707 — Resource Indicators for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8707)
- [RFC 8693 — OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693)
- [RFC 9449 — OAuth 2.0 Demonstrating Proof of Possession (DPoP)](https://www.rfc-editor.org/rfc/rfc9449)
- [MCP Authorization Specification (2025-06-18)](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization)
- [P07 · The Model Context Protocol](../02-how-ai-and-agents-work/P07-model-context-protocol.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F08 · Authorization models](F08-authorization-models.md) · [📚 Part 1](README.md) · [Next: F10 · Least privilege, ambient authority & the confused deputy ➡](F10-least-privilege-confused-deputy.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
