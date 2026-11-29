<!-- asp:meta id=D10 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Agent identity & authorization

> **ASP-D10** · 🟡 201 · Family: identity & access control · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Giving every AI agent a static shared API key (`GOD_MODE_SERVICE_TOKEN`) reduces least privilege (`F10`) to zero:** the agent acquires every permission of its creator plus access across unrelated users (`A11`). Proper **agent identity & authorization** assigns **distinct cryptographic workload identity per agent**, uses **OAuth Token Exchange (`RFC 8693`) & Resource Indicators (`RFC 8707`)** to mint **short-lived, task-attenuated On-Behalf-Of (`OBO`) tokens**, and evaluates every tool call outside the model inside an **external deterministic policy engine (`K14`)**.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    User["🟩 Human Principal<br/>(user_token + task intent)"]:::trusted --> IdP["🟨 Authorization Server / STS<br/>1 · Per-Agent Identity (act)<br/>2 · RFC 8693 Scope Attenuation<br/>3 · RFC 8707 Target aud + DPoP"]:::control
    Agent["🤖 Workload Identity<br/>(SPIFFE / client_assertion)"]:::trusted --> IdP
    IdP -->|"Short-lived attenuated token<br/>scope = User ∩ Agent ∩ Task"| PEP["🟨 External Policy Engine<br/>(OPA / Cedar / Progent K14)"]:::control
    PEP -->|"Verified authz + aud match"| API["🟪 Downstream Tool / API<br/>(rejects wrong aud or replayed token)"]:::secret
```

Notice the mathematical constraint on authority: effective privilege is the **intersection** `User_Rights ∩ Agent_Max_Capabilities ∩ Current_Task_Scope` (`F09`, `K20`), never the union.

## How it works

1. **Assign distinct agent workload identity (`SPIFFE` / OIDC client credentials, not user impersonation):** Audit logs must distinguish *"`alice` clicked delete"* from *"`refund-agent` acted on behalf of `alice`"* using structured delegation claims (`act` claim in `RFC 8693`, `F07`, `K30`).
2. **Mint On-Behalf-Of (OBO) attenuated tokens via `RFC 8693` + `RFC 8707`:** Exchange a broad user session token for a tightly downscoped short-TTL token bound specifically to one target downstream resource (`resource=https://billing.internal`, `scope=invoices:read`, `RFC 8707` `aud` claim) — stopping token passthrough and rogue-server token replay (`D07`, `F09`, `K20`).
3. **Bind tokens to the agent caller (`RFC 9449 DPoP` / mTLS):** Prevent bearer-token theft (`OpenClaw`, log leaks `A14`) from turning a copied token string into usable replay anywhere else (`K20`).
4. **Keep authorization decisions in external Policy Enforcement Points (`K14`):** Never pass unrestricted credentials to an agent expecting prompt rules to restrict scopes; enforce RBAC/ABAC/ReBAC (`F08`) inside an external gateway or deterministic policy engine (`OPA`, `Cedar`, `Progent`) evaluating `who`, `for_whom`, `taint`, and `action_arguments` (`F11`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Confused-deputy cross-tool escalation (`A11`, `L12`), cross-service token replay (no token passthrough, `D07`), and bloated ambient-service-account blast radii | Misuse within the legitimate granted `scope` during a single authorized task unless paired with `D04` taint checks, `D06` HITL, or argument guards (`K15`) |
| Shared multi-tenant token leaks & unattributable autonomous actions in audit logs (`K30`) | Compromised IdP or hardcoded static secrets bypassing STS entirely |

## Costs & trade-offs

- **Infrastructure maturity required:** Adopting STS (`RFC 8693`), `aud`-aware MCP servers (`RFC 8707`), and `DPoP` adds Identity Provider (IdP) configuration overhead compared to dropping a single bearer secret in `.env`.
- **Token latency vs TTL:** Short-lived tokens (`1–5 minutes`) demand lightweight caching/refresh logic in the agent harness while remaining invisible to the LLM (`K19`).

### Brownfield Identity & Legacy Backend Bridge

Most enterprise backends (legacy ERPs, internal REST APIs, older SaaS connectors) do not accept `RFC 8693` delegated tokens, `RFC 8707` `aud` claims, or `DPoP` sender-constrained proofs — they still authenticate with static API keys, OAuth client credentials, or shared service accounts. Bridge brownfield systems without abandoning per-user attribution:

1. **Terminate short-lived user tokens at an MCP Gateway / Credential Broker (`K19`, `S08`):** The agent harness authenticates to the gateway using a short-lived `aud = gateway` user-delegated token and never touches the backend secret.
2. **Enforce gateway-side authorization before secret injection:** Validate caller `sub`, role/group entitlements, and argument constraints in deterministic gateway code before mapping to the backend credential.
3. **Isolate and wrap static secrets:** Create dedicated, least-privilege service integration accounts per tool group rather than sharing org-admin keys, store them KMS-encrypted inside the broker (`tenant-KEK + per-user-DEK envelope caching`, `S08`), inject `X-Request-ID` / `On-Behalf-Of` audit headers, and enforce strict rotation + egress allowlists.
4. **Bind commercial authorization mandates cleanly:** For delegated payments or high-stakes consumer transactions, pair user delegation with signed intent and cart mandates rather than open-ended wallet tokens (see [`S13`](../../08-system-design/S13-agentic-commerce-agent.md)).
5. **User-Leg Brownfield Bridge (SAML 2.0 / AD / Kerberos):** Enterprise customers often authenticate engineers or employees via **SAML 2.0-only IdPs or on-prem Active Directory / Kerberos** rather than native OIDC/DPoP. Terminate legacy corporate SSO at a **gateway identity broker** that exchanges SAML assertions into downscoped OIDC/STS tokens via **`RFC 7522` (`urn:ietf:params:oauth:grant-type:saml2-bearer`) -> `RFC 8693`** before tool dispatch, plus SCIM offboarding revocation (`S08`).

## Where it comes from

- **Open Internet Standards:** `RFC 8693` (OAuth 2.0 Token Exchange — supported natively in Keycloak/custom STSs; bridged via `RFC 7523` `jwt-bearer` OBO in Microsoft Entra ID and `SPIFFE/SPIRE` workload attestation), `RFC 8707` (Resource Indicators, Feb 2020), `RFC 9728` (Protected Resource Metadata), `RFC 9449` (DPoP, Sep 2023), `OAuth 2.1` (`draft-ietf-oauth-v2-1`), and the [`MCP Auth Spec (2025-11-25)`](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) (building on `2025-06-18`'s Resource Server + `RFC 8707`/`9728` + no-passthrough requirements and adding `CIMD`, distinguishing token passthrough from OAuth proxy confused-deputy consent flows).
- **Classic origins:** Saltzer & Schroeder **Least Privilege (`1975`, `F06`)** and Hardy **Confused Deputy (`1988`, `F10`)**.

## Related techniques

- [F09 · OAuth 2.0 & OIDC](../../01-security-fundamentals/F09-oauth-oidc.md) · [A11 · Identity & privilege abuse](../../04-attack-classes/A11-identity-privilege-abuse/README.md)
- [K14 · Policy engines](../techniques/K14-policy-engines.md) · [K19 · Secret brokering](../techniques/K19-secret-brokering.md) · [K20 · Scoped credentials](../techniques/K20-scoped-credentials.md)
- [S08 · Internal MCP gateway design](../../08-system-design/S08-mcp-gateway.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D09 · Securing coding agents & AI in CI](D09-securing-coding-agents.md) · [📚 Part 7A](README.md) · [Next: D11 · Multi-agent security ➡](D11-multi-agent-security.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
