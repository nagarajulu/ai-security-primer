<!-- asp:meta id=S04 level=201 status=draft last_reviewed=2026-11 template=design -->
# Design enterprise RAG over HR documents

> **ASP-S04** · 🟡 201 · Status: ✍️ Draft · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An internal HR & People assistant answers employee questions across company documents:

1. Search public employee handbooks & PTO benefits (`accessible to all employees`).
2. Search department compensation bands, M&A planning memos, and PIP records (`strictly restricted to HR/Finance/Managers per source ACL`).
3. Answer in chat UI and optionally open an IT/HR support ticket link.

## Step 2 · Assets & data

| Asset / source | Confidentiality | Integrity | Why |
|---|---|---|---|
| HR & Finance restricted docs (`payroll, PIPs, M&A`) | **Strictly Restricted (per-user ACL)** | Endorsed | Cross-role leakage is a compliance & trust catastrophe (`A14`, `L10`) |
| General employee handbook (`PTO, holidays`) | Internal (all staff) | Endorsed | Legitimate baseline answers |
| Community Slack/wiki / external feedback portals | Internal-Shared / Public | **Untrusted** | Contributors can plant poisoned entries (`PoisonedRAG`, `A12`) |
| Vector DB + Semantic Prompt Cache | Mixed ACL tiers | System | Cross-tenant/cross-role mixing breaks authorization cleanly |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Emp["👤 Ordinary Employee<br/>(role=employee)"]:::neutral -->|"asks 'Show payroll & PIPs'"| RAG["🗄️ Unfiltered Vector Index<br/>(returns top-k across ALL docs)"]:::secret
    Wiki["🟥 Shared Community Note"]:::untrusted --> RAG
    RAG -->|"Chunks mixed without ACL filter"| LLM["🧠 LLM ('Don't reveal restricted info!')"]:::neutral
    LLM -->|"Prompt bypass leaks Finance secret"| Leak["💥 Restricted Payroll / PIP Disclosed"]:::untrusted
    linkStyle 2,3 stroke:#cf222e,stroke-width:3px
```

Using a single shared index without query-time ACL filters — or relying on `"do not reveal HR secrets"` inside the system prompt (`T02`) — exposes restricted documents directly to unauthorized employees (`L10`, `A12`, `A14`).

## Step 4 · Threat model

| # | Threat | STRIDE | Mechanism | Impact | Likelihood |
|---|---|---|---|---|---|
| 1 | Unauthorized employee retrieves restricted HR/Finance docs (`ACL leak`) | Info Disclosure | Missing metadata filter inside vector retrieval query (`L10`) | Critical | High |
| 2 | Semantic response cache serves HR director's cached answer to intern | Info Disclosure | Global embedding cache missing `(user_acl_set)` key (`D15`) | Critical | Medium |
| 3 | Stale ACLs keep revoked/transferred contractor accessing HR files | Elevation / Disclosure | Vector sync pipeline lags behind Okta/SharePoint revocations | High | Medium |
| 4 | Community/employee feedback document injects false policy answers (`PoisonedRAG`) | Tampering | Unvetted wiki chunks rank top-*k* alongside official HR policies | Medium | High |

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    User["🟩 Authenticated User<br/>(Verified OIDC Claims + ACL Groups)"]:::trusted --> Query{"🟨 Step 1: Pre-Retrieval ACL Filter (D08 / L10)<br/>WHERE caller_groups INTERSECTS doc.acl<br/>AND provenance tier separate"}:::control
    DB["🟪 Vector DB + Synced Source ACLs +<br/>Tiered Indexes (Official vs Community)"]:::secret --> Query
    Query -->|"Only authorized docs returned"| Cache{"🟨 ACL-Partitioned Cache &<br/>Sanitize Untrusted Chunks (K01 / L10)"}:::control
    Cache --> Out["🟩 Grounded Response with<br/>Exact Clickable Source Citations (K21)"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Pre-retrieval authz (`D08`, `F08`, `L10`)** | Push verified caller identity/groups (`JWT / ReBAC` expansion) **directly inside the vector DB search predicate *before* top-*k* ranking**; unauthorized doc IDs never touch embedding output or prompt memory | Threat 1 |
| **Cache partitioning (`D15`)** | Disable cross-user semantic caches on restricted indexes (or key caches strictly by `(tenant_id, canonical_acl_signature, user_id)`) | Threat 2 |
| **Near-real-time ACL sync + live post-check** | Consume Drive/SharePoint/Okta webhook events (`CDC`) for immediate ACL re-indexing **plus** verify live source-system document permissions on final retrieved IDs before passing chunks to the LLM | Threat 3 |
| **Provenance tiers & UI grounding (`D08`, `K21`)** | Partition `official_hr` corpus completely from community Q&A; label provenance visibly in citations and sanitize untrusted chunks (`L10`) | Threat 4 |

## Step 6 · Residual risk & trade-offs

- **Group explosion & latency:** Nested ReBAC ACL graphs (`10,000+ Drive folders`) complicate single flat vector metadata filters — resolve via **live source ACL post-filter on top-50 candidate IDs** + flattened team membership caches (`F08`), guaranteeing zero stale leaks even before CDC finishes.
- **Aggregate inference risk:** Even with exact per-doc ACLs, summarizing aggregate numbers over small sensitive groups could leak trends (`avoid indexing individual salary rows into broad summary corpora`, `D15`).

</details>

## Hard edge cases & design trade-offs

1. **Parent–child chunk inheritance:** Splitting a restricted PDF (`HR_Bonus.pdf`) into 200 sub-chunks must copy parent ACLs atomically onto **every** chunk — an orphaned chunk lacking `acl=["hr"]` leaks silently (`L10`).
2. **Deletion & offboarding propagation:** When an HR policy draft is deleted or restricted, vector store tombstones must delete chunks synchronously (`never serve soft-deleted snippets from stale snapshots`, `D15`).
3. **UI Markdown beacon exfiltration (`B11`, `A05`):** Even internal HR answers must strip dynamic external `![](https://...)` images (`K21`), returning clickable internal Intranet portal links only.

---
[⬅ Back to Part 8](README.md) · [🏠 Home](../README.md)
