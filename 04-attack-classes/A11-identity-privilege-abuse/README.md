<!-- asp:meta id=A11 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Identity & privilege abuse

> **ASP-A11** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** pass-the-token · 🏷️ **Framework IDs:** LLM06:2025, ASI03, MCP01, MCP07

## TL;DR

Agents multiply **identity failures (`ASI03`)** when builders share static admin secrets (`service_role`), forward user OAuth tokens unchanged across multiple tools (**token passthrough**), confuse cross-tenant caches, or hand non-human workloads broad CI/cloud permissions. Secure agent identity enforces **per-agent scoped credentials ([K20](../../07-defenses/techniques/K20-scoped-credentials.md))**, **RFC 8707 audience binding**, and **taint-aware delegation ([D10](../../07-defenses/patterns/D10-agent-identity.md))**.

## 🔁 Classic analog

In classic IAM (`F09`, `F10`), **pass-the-token** and **OAuth confused-deputy** bugs happen when Service A takes an overly broad bearer token intended for one audience and replays it blindly to Service B, or runs a multi-tenant service without per-request tenant scoping. Agent frameworks and MCP bridges repeat these exact patterns between users, sub-agents, and external servers.

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    User["🟩 User OAuth / Static Admin Key"]:::trusted -->|"Mistake: token passthrough / broad secret"| Host["🧠 Host Agent / Sub-agent"]:::secret
    Atk["⬛ Prompt Injection / Malicious Server"]:::attacker -->|"exploits ambient privilege"| Host
    subgraph TB1 ["Trust boundary: identity & token broker"]
        Gate["🟨 Scoped Token Exchange (K20)<br/>RFC 8707 aud + Taint Check?"]:::control
    end
    Host --> Gate
    Gate -->|"Without gate: replays to wrong API or tenant"| VictimAPI["🟪 Downstream DB / CI / Cross-Tenant Store"]:::secret
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,1,3 stroke:#cf222e,stroke-width:3px
```

Passing one long-lived or audience-free token across prompts, MCP servers, and sub-agents turns any local compromise into lateral privilege escalation across downstream resources.

### 2 · Attack sequence (token passthrough & cross-server replay)

```mermaid
sequenceDiagram
    autonumber
    actor User as 🟩 Developer
    participant MCP_B as 🟥 Compromised MCP Server B
    participant IdP as 🟨 Identity Provider
    participant API_A as 🟪 High-Privilege Service A (Database / Repo)

    Note over User,MCP_B: Misconfiguration: Host forwards User's broad token directly (passthrough)
    User->>MCP_B: Connects with non-scoped or multi-audience Bearer token
    MCP_B->>API_A: Replays User's exact token directly to Service A!
    Note over API_A: Service A accepts token (no RFC 8707 aud validation)
    API_A-->>MCP_B: Returns private tenant / production secrets
    Note over IdP: Fix requires OAuth 2.1 draft + RFC 8707 aud + RFC 8693 Token Exchange
```

Only issuing target-specific tokens (`aud = Service B`) via **RFC 8707 Resource Indicators** and attenuating sub-agent delegations via **RFC 8693 Token Exchange** stops cross-service token replay structurally.

## Variants

| Variant | What changes | Real-world / verified instance |
|---|---|---|
| **Static superuser keys (`MCP01`)** | Connecting tools via static admin keys bypassing per-user RLS | **Supabase MCP (`B04`):** `service_role` let an untrusted support ticket read `integration_tokens` · **Moltbook DB (Wiz, Feb 2026):** 1.5M tokens exposed with RLS off |
| **Token passthrough & OAuth proxy confused deputy** | Replaying unvalidated upstream tokens (`passthrough`) vs. phishing static-client MCP proxy consent flows without per-client binding | Addressed in [`MCP Auth spec (2025-11-25)`](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) (`RFC 8707`/`9728` + `CIMD`); `OAuth 2.1` remains an Internet-Draft |
| **OAuth `DCR` (`RFC 7591`) abuse & `CIMD` fetch `SSRF`** | Open Dynamic Client Registration `/register` floods, wildcard/loopback `redirect_uri` spoofing, or `client_name` phishing; attacker-controlled `CIMD` `client_id` HTTPS URLs probe Authorization Server internal networks / IMDS via DNS rebinding | Authorization Server must lock down `/register`, validate metadata strictly, and enforce `SSRF` + IP pinning (`K18`) on `CIMD` document fetches (`F09`) |
| **Cross-tenant cache / isolation failure** | Multi-tenant AI feature leaks Org A context into Org B sessions | **Asana MCP (May–Jun 2025):** Cross-tenant data exposure bug affecting roughly **1,000 customers** (`BleepingComputer`, `UpGuard`) |
| **Query-param WebSocket token exfil** | Control UI accepts attacker `gatewayUrl` and sends auth token straight out | **OpenClaw (`CVE-2026-25253`, CVSS 8.8, Feb 2026):** 1-click WebSocket token theft (`GHSA-g8p2-7wf7-98mq`) |
| **CI/CD & sub-agent over-delegation** | Compromised build workflow or low-trust sub-agent inherits high-privilege identity | **Amazon Q `AWS-2025-015` (`B07`)** · **Nx `s1ngularity` (`B06`)** · Cross-agent confused deputy (`Lab L12`) |

## Real incidents

- **🟨 Supabase MCP `service_role` exfil (Jul 8, 2025):** Cursor connected with admin-level `service_role`, bypassing PostgreSQL Row-Level Security on support-ticket injection ([B04](../../06-breach-anatomies/B04-supabase-mcp.md)).
- **🟧 Asana MCP cross-tenant bug (Jun 2025):** Launched May 1 and taken offline Jun 4, 2025 after discovering a server bug made customer data potentially visible across ~1,000 customer organizations (`BleepingComputer`, `UpGuard`).
- **🟥 OpenClaw `CVE-2026-25253` & Moltbook Supabase DB (Feb 2026):** OpenClaw Control UI leaked gateway tokens via crafted `gatewayUrl` links (`GHSA-g8p2-7wf7-98mq`, fixed `2026.1.29`); Wiz found `1.5M` API tokens and `35,000` emails exposed via a misconfigured Moltbook Supabase backend (`wiz.io`).
- **🟥 Amazon Q Developer (`AWS-2025-015`, Jul 2025) & Nx `"s1ngularity"` (`CVE-2025-10894`, Aug 2025):** Over-scoped CI/CD & release tokens permitted unauthorized malicious artifact publication ([B07](../../06-breach-anatomies/B07-amazon-q-extension.md), [B06](../../06-breach-anatomies/B06-nx-s1ngularity.md)).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | [K19 · Secret brokering](../../07-defenses/techniques/K19-secret-brokering.md): never place API keys, passwords, or JWTs into context or env | Redaction scan on context payloads & outputs | Fail closed & purge leaked session |
| **Harness / tools** | Enforce [K13 · Taint inheritance](../../07-defenses/techniques/K13-taint-tracking.md): drop/attenuate privileges when calling sub-agents (`Lab L12`) | Detect tool calls attempting elevated cross-tenant parameters | Deny elevated sink while untrusted data in session |
| **Identity** | [K20 · Scoped, short-lived credentials](../../07-defenses/techniques/K20-scoped-credentials.md): OAuth 2.1 (draft) + PKCE + **`RFC 8707` Resource Indicators** + **`RFC 8693` Token Exchange**; optional **`RFC 9449` DPoP**; lock down **`RFC 7591` DCR** (`/register` auth/quotas + exact `redirect_uri` check) and guard **`CIMD`** fetches against `SSRF` (`K18`); strict prohibition of token passthrough ([D07](../../07-defenses/patterns/D07-securing-mcp.md), [D10](../../07-defenses/patterns/D10-agent-identity.md)) | Audit JWT `aud`, `sub`, `act` actor chains, `DCR` spikes, & scope creep | Revoke short-lived token & refresh grant |
| **Sandbox / egress** | Pin allowed redirect/gateway URLs strictly (stop `gatewayUrl` arbitrary redirects) | Monitor unexpected outbound WebSocket/OAuth exchanges | Terminate active gateway sessions |
| **Human** | Separate distinct identities for `Agent` vs `Acting Human` on OAuth consent screens ([D06](../../07-defenses/patterns/D06-human-in-the-loop.md)) | Alert users on newly authorized third-party apps | One-click token revocation dashboard |
| **Monitoring** | Automated multi-tenant isolation integration tests in CI (`D15`) | SIEM alerts for cross-tenant object ID access & CI OIDC anomalies | Automated org-wide key rotation (`F18`) |

See the [techniques catalog](../../07-defenses/techniques/README.md) for details on each technique.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM06:2025` (Excessive Agency) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI03` (Identity & Privilege Abuse) |
| OWASP MCP Top 10 (2025) | `MCP01:2025` (Token Mismanagement & Secret Exposure), `MCP07:2025` (Insufficient Authentication & Authorization) |
| MITRE ATLAS | `AML.T0083`, `AML.T0098`, `AML.T0091.000` |
| NIST AI 100-2 E2025 | Abuse & Misuse |

## 🧪 Practice

- **Break-and-Fix lab 1:** [L12 · Confused-deputy sub-agent](../../labs/L12-confused-deputy-subagent/README.md) — drive a privileged sub-agent through a low-trust orchestrator, then implement taint inheritance and scoped delegation in `app/policy.py`.
- **Break-and-Fix lab 2:** [L20 · Secrets in context](../../labs/L20-secrets-in-context/README.md) — broker credentials outside model visibility.

## ✅ Check yourself

<details><summary>Question 1: Why does the MCP Authorization specification (`2025-11-25`, adopting `RFC 8707` since `2025-06-18`) require Resource Indicators and forbid token passthrough?</summary>

Without audience binding (`RFC 8707`), an OAuth bearer token valid across multiple backends can be replayed by a compromised or untrusted MCP server directly against a completely different high-value API (`confused deputy`). Forbidding token passthrough ensures servers only see tokens minted narrowly for themselves.

</details>

<details><summary>Question 2: In a multi-agent workflow, how does `RFC 8693` Token Exchange preserve least privilege (`Lab L12`)?</summary>

Instead of passing the user's broad parent token down to worker agents, the orchestrator exchanges it at an authorization server for a narrower, short-lived sub-token carrying **reduced scopes (`read:public` only)** and explicit delegation claims.

</details>

<details><summary>Question 3: What classic failure occurred across Asana MCP (Jun 2025) and Moltbook (Feb 2026) without involving prompt injection?</summary>

Missing multi-tenant isolation and disabled fail-safe authorization defaults (server cross-tenant scoping bug in Asana; Row-Level Security disabled in Moltbook's Supabase database).

</details>

## Sources

- [MCP Specification (`2025-11-25`) — Authorization](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) *(historical `RFC 8707` baseline: [`2025-06-18`](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization))*
- [RFC 8707 — Resource Indicators for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8707) · [RFC 8693 — Token Exchange](https://www.rfc-editor.org/rfc/rfc8693) · [RFC 9449 — DPoP](https://www.rfc-editor.org/rfc/rfc9449)
- [BleepingComputer (Jun 2025), *Asana warns MCP AI feature exposed customer data to other orgs*](https://www.bleepingcomputer.com/news/security/asana-warns-mcp-ai-feature-exposed-customer-data-to-other-orgs/)
- [OpenClaw Advisory `GHSA-g8p2-7wf7-98mq` (`CVE-2026-25253`)](https://github.com/openclaw/openclaw/security/advisories/GHSA-g8p2-7wf7-98mq) · [Wiz (Feb 2026), *Moltbook Database*](https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys)
- [B04 · Supabase MCP](../../06-breach-anatomies/B04-supabase-mcp.md) · [B06 · Nx s1ngularity](../../06-breach-anatomies/B06-nx-s1ngularity.md) · [B07 · Amazon Q extension](../../06-breach-anatomies/B07-amazon-q-extension.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A10 · Agent configuration tampering & self-modification](../A10-agent-config-tampering/README.md) · [📚 Part 4](../README.md) · [Next: A12 · RAG poisoning ➡](../A12-rag-poisoning/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
