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
| **Pre-retrieval authz & isolation (`D08`, `F08`, `L10`)** | Enforce physical multi-tenant & sensitivity-tier separation (per-tenant vector collections/namespaces or Postgres partitions with `FORCE ROW LEVEL SECURITY` + per-tenant BM25 indexes), push flattened caller `ACL` groups inside both vector and BM25 queries **before top-*k* ranking**, and verify over-fetched candidates via batched short-TTL ReBAC PDP checks (`reconciling explicit Deny > Allow overrides and nested AD/IdP groups, failing closed on 429/timeout`) | Threat 1 |
| **Cache partitioning & safe invalidation (`D15`)** | **Default: disable cross-user semantic response caching on ACL-restricted corpora.** If enabled strictly for single-user or homogeneous-group speedups, store exact cited `doc_id`s + `acl_version`/`content_hash` and re-check against the short-TTL PDP cache before returning a hit (`fail closed if expired or revoked`) | Threat 2 |
| **Event-driven ACL sync + compaction lifecycle** | Subscribe to Drive/SharePoint/Okta CDC events (`webhooks`) for near-real-time re-indexing, verify candidate IDs against **batched `30–120s` TTL PDP group caches** (never uncached 50-call synchronous Graph API loops that hit `429`), fail closed on error, and propagate tombstones across vector segment compactions and backup TTLs | Threat 3 |
| **Provenance tiers, privacy & EU AI Act (`D08`, `D15`, `D16`)** | Separate `official_hr` corpus completely from community Q&A (`L10`); pin inference to private VPC / **ZDR (`PrivateLink` / `PSC`) + `CMEK`** (`Topology 2/3` in `D15`); scope HR assistant strictly to read-only policy lookup unless full **EU AI Act Annex III High-Risk** governance (`D16`) covers employment/PIP decisions | Threat 4 |

### Vector DB & hybrid search security internals

- **Physical tenant isolation vs. shared metadata filtering:** Shared single-table multi-tenant vector indexes risk catastrophic leaks on one omitted `WHERE` clause (`A14`) and contaminate cross-tenant BM25 term-frequency statistics (leaking rare project codewords). Isolate enterprise tenants via separate collections/namespaces (`Qdrant`/`Pinecone`) or PostgreSQL declarative partitioning backed by `FORCE ROW LEVEL SECURITY`, reserving intra-tenant metadata filtering for document-level groups within a single tenant.
- **Selective-filter HNSW recall collapse:** Approximate Nearest Neighbor graphs (`HNSW`) break when a restrictive ACL predicate rejects >95% of global neighbors (returning zero results or skipping authorized docs). Mitigate via HNSW pre-filtering with bitmap/ACORN traversal, higher `ef_search` over-fetching verified against batched PDP caches (`F08`), or partitioning restricted sensitivity tiers (`HR/M&A` vs `all_staff`) physically.

## Step 6 · Residual risk & trade-offs

- **Group explosion, Graph `429` throttling, & explicit-Deny fidelity:** Reconciling nested AD/Okta groups (`10,000+` Drive/SharePoint folders) and **explicit `Deny` overrides** (`SharePoint`/`Confluence` space restrictions overriding inherited `Allow`) cannot rely on naive uncached 50-call live SaaS API lookups per query without hitting `HTTP 429` rate limits and latency budgets. Combine physical sensitivity-tier partitioning, flattened index group predicates across **both vector and BM25 lexical indexes**, webhook/CDC invalidation, and a **batched `30–120s` short-TTL PDP cache that fails closed on timeout/`429`**.
- **Aggregate inference & phased hardening (`D15`, `S00`):** Summarizing aggregate numbers over small sensitive groups still leaks trends (exclude raw salary rows from broad corpora). **Phased rollout (`S00`):** ship single-tier `all_staff` corpus + ZDR/`PrivateLink` on **Day-1**, add ReBAC PDP group cache + dual vector/BM25 ACL parity + provenance tiers by **Day-30**, and automate CDC tombstone/compaction verification + GDPR deletion SLAs (`D15`) by **Day-90**.

</details>

## Hard edge cases & design trade-offs

1. **Parent–child chunk inheritance:** Splitting a restricted PDF (`HR_Bonus.pdf`) into 200 sub-chunks must copy parent ACLs atomically onto **every** chunk — an orphaned chunk lacking `acl=["hr"]` leaks silently (`L10`).
2. **Deletion lag, segment compaction & backups:** Deleting a file rarely purges bytes instantaneously — CDC pipelines have lag, ANN engines retain deleted vectors inside immutable segments until **segment compaction / `VACUUM`** completes, and point-in-time snapshots survive until **backup TTL expiration**. Exclude deleted IDs immediately via a transactional metadata filter alongside live source ACL checks.
3. **UI Markdown beacon exfiltration (`B11`, `A05`):** Even internal HR answers must strip dynamic external `![](https://...)` images (`K21`), returning clickable internal Intranet portal links only.

## Further reading

- [P04 · Embeddings & RAG](../02-how-ai-and-agents-work/P04-embeddings-and-rag.md) · [F08 · Authorization models](../01-security-fundamentals/F08-authorization-models.md)
- [D08 · Securing RAG & memory](../07-defenses/patterns/D08-securing-rag-and-memory.md) · [D15 · Data governance for AI](../07-defenses/operating/D15-data-governance.md)
- [Lab L10 · RAG corpus poisoning & ACL leaks](../labs/L10-rag-poisoning/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S03 · Design a coding agent that runs in CI](S03-ci-coding-agent.md) · [📚 Part 8](README.md) · [Next: S05 · Design a customer-support agent that can issue refunds ➡](S05-refund-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
