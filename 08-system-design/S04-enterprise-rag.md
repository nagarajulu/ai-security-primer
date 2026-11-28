<!-- asp:meta id=S04 level=201 status=reviewed last_reviewed=2026-11 template=design -->
# Design enterprise RAG over HR documents

> **ASP-S04** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An internal HR & People assistant answers employee questions across company documents:

1. Search public employee handbooks & PTO benefits (accessible to all employees).
2. Search department compensation bands, M&A planning memos, and PIP records (`strictly restricted to HR/Finance/Managers per source ACL`).
3. Answer in chat UI and optionally open an IT/HR support ticket link.

## Step 2 · Assets & data

| Asset / source | Confidentiality | Integrity | Why |
|---|---|---|---|
| HR & Finance restricted docs (payroll, PIPs, M&A) | **Strictly Restricted (per-user ACL)** | Endorsed | Cross-role leakage is a compliance & trust catastrophe (`A14`, `L10`) |
| General employee handbook (`PTO, holidays`) | Internal (all staff) | Endorsed | Legitimate baseline answers |
| Community Slack/wiki / external feedback portals | Internal-Shared / Public | **Untrusted** | Contributors can plant poisoned entries (`PoisonedRAG`, `A12`) |
| Vector DB + Semantic Prompt Cache | Mixed ACL tiers | System | Cross-tenant/cross-role mixing breaks authorization |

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

Using a single shared index without query-time ACL filters — or relying on "do not reveal HR secrets" inside the system prompt (`T02`) — exposes restricted documents directly to unauthorized employees (`L10`, `A12`, `A14`).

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
| **Pre-retrieval authz & isolation (`D08`, `F08`, `L10`)** | Enforce physical multi-tenant separation (per-tenant vector collections/namespaces or Postgres partitions with `FORCE ROW LEVEL SECURITY` + per-tenant BM25 indexes), push caller `ACL` groups inside the query **before top-*k* ranking**, and re-verify live source permissions | Threat 1 |
| **Cache partitioning & safe invalidation (`D15`)** | **Default: disable cross-user semantic response caching on ACL-restricted corpora.** If enabled strictly for single-user or homogeneous-group speedups, store exact cited `doc_id`s + `acl_version`/`content_hash` and re-check live ACLs before returning a hit | Threat 2 |
| **Event-driven ACL sync + compaction lifecycle** | Subscribe to Drive/SharePoint/Okta CDC events (`webhooks`) for near-real-time re-indexing, run explicit live ACL post-checks on top-*k* IDs (`covers CDC lag`), and propagate tombstones across vector segment compactions and backup TTLs | Threat 3 |
| **Provenance tiers & UI grounding (`D08`, `K21`)** | Separate `official_hr` corpus completely from community Q&A; label provenance visibly in citations and sanitize untrusted chunks (`L10`) | Threat 4 |

### Vector DB & hybrid search security internals

- **Physical tenant isolation vs. shared metadata filtering:** Shared single-table multi-tenant vector indexes risk catastrophic leaks on one omitted `WHERE` clause (`A14`) and contaminate cross-tenant BM25 term-frequency statistics (leaking rare project codewords). Isolate enterprise tenants via separate collections/namespaces (`Qdrant`/`Pinecone`) or PostgreSQL declarative partitioning backed by `FORCE ROW LEVEL SECURITY`, reserving intra-tenant metadata filtering for document-level groups within a single tenant.
- **Selective-filter HNSW recall collapse:** Approximate Nearest Neighbor graphs (`HNSW`) break when a restrictive ACL predicate rejects >95% of global neighbors (returning zero results or skipping authorized docs). Mitigate via HNSW pre-filtering with bitmap/ACORN traversal, higher `ef_search` over-fetching + exact live ReBAC ACL post-checks (`F08`), or partitioning restricted sensitivity tiers (`HR/M&A` vs `all_staff`) physically.

## Step 6 · Residual risk & trade-offs

- **Group explosion & latency:** Nested ReBAC ACL graphs (10,000+ Drive folders) complicate single flat vector metadata filters — resolve via tenant/tier pre-filtering, **live source ACL verification on over-fetched top-50 candidate IDs** (`F08`), and flattened team membership caches, guaranteeing zero stale leaks during CDC propagation windows.
- **Aggregate inference risk:** Even with exact per-doc ACLs, summarizing aggregate numbers over small sensitive groups could leak trends (avoid indexing individual salary rows into broad summary corpora; `D15`).

</details>

## Hard edge cases & design trade-offs

1. **Parent–child chunk inheritance:** Splitting a restricted PDF (`HR_Bonus.pdf`) into 200 sub-chunks must copy parent ACLs atomically onto **every** chunk — an orphaned chunk lacking `acl=["hr"]` leaks silently (`L10`).
2. **Deletion lag, segment compaction & backups:** Deleting a file rarely purges bytes instantaneously — CDC pipelines have lag, ANN engines retain deleted vectors inside immutable segments until **segment compaction / `VACUUM`** completes, and point-in-time snapshots survive until **backup TTL expiration**. Exclude deleted IDs immediately via a transactional metadata filter alongside live source ACL checks.
3. **UI Markdown beacon exfiltration (`B11`, `A05`):** Even internal HR answers must strip dynamic external `![](https://...)` images (`K21`), returning clickable internal Intranet portal links only.

---
<!-- BEGIN:NAV -->
[⬅ Prev: S03 · Design a coding agent that runs in CI](S03-ci-coding-agent.md) · [📚 Part 8](README.md) · [Next: S05 · Design a customer-support agent that can issue refunds ➡](S05-refund-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
