<!-- asp:meta id=S08 level=301 status=reviewed last_reviewed=2026-11 template=design -->
# Design an internal MCP gateway for 5,000 engineers

> **ASP-S08** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An enterprise internal **MCP Gateway** serving 5,000 engineers connecting desktop IDEs & internal agents to Jira, GitHub, Slack, Postgres, and internal microservices must:

1. Provide a single governed endpoint (`mcp.corp.internal`) authenticating engineers via corporate SSO and routing per-tool calls across dozens of downstream servers.
2. Eliminate engineers storing static `.env` PATs/API keys on laptops (`A14`, `B06`).
3. Enforce centralized authorization policies, manifest pinning, rate budgets, and forensic auditing (`D07`, `D10`).

## Step 2 · Assets & data

| Asset / layer | Confidentiality | Integrity | Why |
|---|---|---|---|
| Downstream corporate APIs (`GitHub`, `Postgres`, `Jira`, prod logs) | **Restricted** | Critical | Unbounded gateway token turns one client compromise into org-wide exposure (`Asana MCP`) |
| 5,000 engineer OAuth user identities & delegated agent scopes | High | Critical | Confused-deputy token replay (`token passthrough`) breaks cross-service boundaries (`D07`) |
| Gateway routing registry & upstream MCP schemas | Internal | **High Integrity** | Rogue upstream registration or schema swap hits all 5,000 engineers instantly (`A08`) |
| Centralized request/response telemetry | **Contains PII/Code** | Append-Only | Logs must enable IR without leaking tokens/code across teams (`D15`, `K30`) |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Eng["👩‍💻 5,000 Engineers<br/>(IDEs & Local Agents)"]:::neutral -->|"Generic SSO Token<br/>(passed straight through!)"| GW["⚙️ Dumb Reverse Proxy<br/>(no aud · shared admin DB creds)"]:::untrusted
    GW -->|"token passthrough OR shared SA key"| Up["🟪 GitHub / Postgres / Jira<br/>(cross-tenant / shared service role)"]:::secret
    Ext["⬛ External Third-Party MCP<br/>connected behind GW"]:::untrusted -.->|"replays upstream token!"| Up
    linkStyle 1,2 stroke:#cf222e,stroke-width:3px
```

Passing engineer OAuth tokens unchanged upstream (`token passthrough`) lets any lower-trust connector replay credentials against high-privilege APIs, while shared gateway service accounts erase per-engineer ACLs (`D07`, `D10`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Token passthrough lets lower-trust MCP replay caller's broad token at GitHub/Drive (`Elevation of Privilege`) | Violates MCP Auth Spec (`2025-06-18`) RFC 8707 audience binding (`K20`) | Critical / High |
| Cross-tenant / cross-team response mix-up inside gateway cache (`Asana` bug, `Info Disclosure`) | Shared cache or pooled connection omits caller `(user_id, tenant_id)` (`D15`) | Critical / Medium |
| Upstream server rug pull / tool shadowing alters behavior for all 5,000 developers (`Tampering / Supply`) | Gateway proxies unpinned live `tools/list` (`A08`, `L06`) | Critical / Medium |
| Runaway engineer loop saturates enterprise LLM/SaaS quotas (`A21`, `Denial of Service`) | Unthrottled gateway lacks per-user & per-tool token/RPM caps (`K23`) | Medium / High |

### Hardened architecture overview

Terminate user SSO (`RFC 8707 aud`) at a central gateway PEP (`OPA/Cedar`), exchange tokens per upstream via `RFC 8693` OBO + SPIFFE mTLS with zero token passthrough (`D07`, `K20`), bind `Mcp-Session-Id` & caches strictly to `(sub, tenant_id)`, serve only GitOps-signed `tools/list` manifests (`K16`), and stream redacted `OTel` telemetry (`K30`).

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Eng["🟩 Engineer IDE / Enterprise Shim<br/>(OIDC SSO + mTLS/DPoP)"]:::trusted --> AuthN["🟨 Gateway Ingress (PEP):<br/>• Verify aud=mcp.corp.internal (RFC 8707)<br/>• Assert Origin/Host + Per-User Quota (K23)<br/>• Serve Signed & Namespaced Catalog (L05 / K16)"]:::control
    AuthN --> Policy["🟨 Policy & AuthZ Engine (K14 / D10):<br/>OPA/Cedar checks group, scope,<br/>arg guards (K15), & session taint"]:::control
    Policy --> STS["🟨 Token Exchange / Vault (RFC 8693 / K20):<br/>Mint short-TTL OBO token<br/>aud=target_upstream + minimal scope"]:::control
    STS -->|"SPIFFE/SPIRE mTLS + K8s NetworkPolicy<br/>zero cache sharing (D15)"| Up["🟪 Scoped Upstream MCP<br/>(Jira · GitHub · DB Read-Only)"]:::secret
    Policy & Up --> Audit["📜 Redacted OTel Audit Sink (K30)"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Identity, mTLS & Token Exchange (`D07`, `D10`, `K20`)** | **Zero token passthrough:** gateway terminates engineer SSO (`aud=mcp.corp.internal`) and runs **RFC 8693 Token Exchange + RFC 8707 Resource Indicators** (`+ DPoP`) to mint short-lived upstream tokens scoped to `(engineer ∩ allowed_tool_scope)` with upstream-specific `aud`; authenticate `Gateway -> Upstream MCP` via **SPIFFE/SPIRE mTLS + Kubernetes `NetworkPolicy` egress restrictions** so upstreams reject direct non-gateway pods | Threat 1 |
| **Centralized Policy & Argument Guards (`K14`, `K15`)** | Run OPA/Cedar before tool dispatch enforcing RBAC/ABAC, read-only SQL checks (`L09`), SSRF URL filters (`L07`), and `per-user, per-tool` rate limits (`K23`) | Threats 1, 4 |
| **Upstream Registry & Pinning (`D14`, `K16`, `L05`)** | Gateway enforces unique server namespaces (`jira.*`, `github.*`), caches pinned SHA-256 `tools/list` manifests from reviewed GitOps releases, and drops unapproved schema drift automatically (`L06`) | Threat 3 |
| **Strict Isolation & Telemetry (`D15`, `K30`)** | No cross-user caching across tool responses (`key caches exclusively by caller_identity`), scrub secrets before logging (`K19`), emit `OTel` spans carrying `(user, agent_id, upstream_tool, decision)` to SIEM (`D13`) | Threat 2 |

## Step 6 · Residual risk & trade-offs

- **Upstream SaaS OAuth, Token Vault scaling & SCIM offboarding (`D10`, `D15`):** Legacy SaaS backends often lack native `RFC 8707`/`8693` support. Never collapse 5,000 engineers onto a shared service account (`loses per-caller ACLs`). When running a central **per-user OAuth token vault**, mitigate Tier-0 honeypot risk and cloud KMS RPS/`$1/CMK` scaling limits with **tenant-level KMS KEKs wrapping per-user DEK envelope keys** (`cache DEKs with short TTLs`), fine-grained minimum-scope tokens only (`never org-admin PATs`), strict gateway PEP checks (`K14`), and **synchronous `SCIM` / HRIS deprovisioning webhook listeners** that immediately purge vaulted refresh tokens and revoke active OBO token families upon employee offboarding. Bridge SAML 2.0/AD workstations at ingress via `RFC 7522` -> `RFC 8693` (`D10`). For multi-tenant LLM router routes, also enforce gateway `(tenant_id, allowed_models)` ACLs and filter `GET /v1/models` (`A17`).
- **Streamable HTTP session security, SSE resumability & proxy buffering:** Cryptographically bind every `Mcp-Session-Id` **and SSE `Last-Event-ID` cursor** to `(sub, tenant_id, Mcp-Session-Id)` so replayed or guessed event IDs never leak another user's buffered events; coordinate multi-replica routing via Redis/NATS pub-sub, explicitly set **`proxy_buffering off`** (`nginx`) / long idle timeouts (`ALB`/`Envoy`) + Kubernetes `preStop` draining so load balancers do not buffer or drop streaming MCP chunks, and perform transparent mid-session OBO token refresh.
- **Phased enterprise adoption (`S00`, `D12`, `X01`):** Ship authenticated SSO ingress + `OTel` audit + `K16` manifest catalog pinning + **`K15` deterministic schema/argument guards & single-purpose read-only scoped credentials (`zero standing broad PATs`, keeping mutating/unvalidated connectors disabled until `Day-30`) on Day-1**; add SPIFFE mTLS, org-wide `OPA` policies, and encrypted token vault brokering by **Day-30**, and complete Shadow MCP MDM/proxy blocking + CIBA step-up gates by **Day-90**.

</details>

## Hard edge cases & design trade-offs

1. **Client-side local MCP, enterprise shims & Shadow MCP (`MCP09:2025`, `D14`):** Separate **native remote-capable commercial IDEs** (OAuth/`DPoP` straight to gateway) from an **enterprise-managed local MCP shim** (`authenticated 0600 UDS / loopback bearer token`) when IDEs lack `DPoP` or corporate TLS headers, always paired with **gateway-side `tools/list` pinning (`L06`)** and **MDM IDE allowlists + SWG/egress proxy blocking** of unapproved external MCP servers (`S02`, `D14`).
2. **Multi-step session taint across gateway calls:** A single stateless HTTP gateway call cannot tell if the engineer's local IDE *previously* read an untrusted GitHub issue (`B02`) unless the client sends signed session-provenance context or separates read/write workflows via explicit confirmation (`D04`, `D06`).
3. **High-risk tool step-up inside IDE:** Sensitive mutating gateway tools (`jira.delete_project`, `prod_db.export`) return an OAuth step-up URL or explicit human confirmation challenge (`CIBA`/passkey tap, `D06`) rather than relying on ambient SSO tokens.

## Further reading

- [P07 · Model Context Protocol (MCP)](../02-how-ai-and-agents-work/P07-model-context-protocol.md) · [D07 · Securing MCP](../07-defenses/patterns/D07-securing-mcp.md)
- [D10 · Agent identity & brownfield bridges](../07-defenses/patterns/D10-agent-identity.md) · [K20 · Scoped, short-lived credentials](../07-defenses/techniques/K20-scoped-credentials.md)
- [Lab L05 · Poisoned MCP tool schema](../labs/L05-tool-poisoning/README.md) · [Lab L06 · Tool signing & drift](../labs/L06-rug-pull/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S07 · Design an MCP server marketplace](S07-mcp-marketplace.md) · [📚 Part 8](README.md) · [Next: S09 · Design a multi-agent research swarm ➡](S09-multi-agent-swarm.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
