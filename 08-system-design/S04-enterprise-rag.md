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

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Unauthorized employee retrieves restricted HR/Finance docs (`Info Disclosure`) | Missing metadata filter inside vector retrieval query (`L10`) | Critical / High |
| Semantic cache serves HR director's cached answer to intern (`Info Disclosure`) | Global embedding cache missing `(user_acl_set)` key (`D15`) | Critical / Medium |
| Stale ACLs keep revoked contractor accessing HR files (`Elevation / Disclosure`) | Vector sync pipeline lags behind Okta/SharePoint revocations | High / Medium |
| Community feedback doc injects false policy answers (`Tampering`) | Unvetted wiki chunks rank top-*k* alongside official HR policies (`PoisonedRAG`) | Medium / High |

### Hardened architecture overview

Isolate sensitivity tiers physically, push flattened caller `ACL` predicates into **both vector and BM25 lexical queries before top-*k* ranking** (`D08`, `L10`), verify over-fetched candidates against batched short-TTL ReBAC PDP caches, partition or disable cross-user semantic caches (`D15`), and isolate inference behind ZDR/`PrivateLink` + `CMEK`.

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    User["🟩 Authenticated User<br/>Verified OIDC Claims & ACL Groups"]:::trusted --> Query["🟨 Step 1: Pre-Retrieval ACL Filter<br/>WHERE caller_groups INTERSECTS doc.acl"]:::control
    DB["🟪 Tiered Vector DB<br/>Synced Source ACLs (Official vs Community)"]:::secret --> Query
    Query -->|"Only authorized docs returned"| Cache["🟨 ACL-Partitioned Cache &<br/>Sanitized Untrusted Chunks"]:::control
    Cache --> Out["🟩 Grounded Response<br/>with Verifiable Citations"]:::trusted
```

### Controls by layer (`D08`, `F08`, `L10`, `D15`, `D16`)

| Layer & Threats | Hardened Control |
|---|---|
| **Pre-retrieval authz & isolation (`Threat 1`)** | Enforce per-tenant vector collections/namespaces or Postgres `FORCE ROW LEVEL SECURITY` + per-tenant BM25 indexes. Push flattened ACL predicates before top-*k* ranking and check over-fetched candidates via batched short-TTL ReBAC PDP caches (fail closed on timeout/`429`). |
| **Cache partitioning & invalidation (`Threat 2`)** | Disable cross-user semantic caching on ACL-restricted corpora by default. When enabled for single-user flows, key by `acl_version`/`content_hash` and re-verify cited `doc_id`s against the PDP before serving. |
| **Event-driven ACL sync & lifecycle (`Threat 3`)** | Subscribe to Drive/SharePoint/Okta CDC webhooks for rapid re-indexing, verify candidate IDs against 30–120s PDP group caches (no uncached Graph loops), and propagate tombstones across vector compactions and backup TTLs. |
| **Provenance tiers & compliance (`Threat 4`)** | Isolate `official_hr` corpus from community Q&A (`L10`), pin inference to private VPC ZDR (`PrivateLink`/`PSC`) + `CMEK`, and enforce **GDPR `Art. 35` DPIA** (`note EU AI Act Art. 27 FRIA targets public-body, public-service, or Annex III 5(b)/(c) credit/insurance deployers, whereas private HR triggers GDPR DPIA unless deploying high-risk HR scoring systems`, `D16`). |

### Vector DB & hybrid search security internals

- **Physical tenant isolation vs. shared metadata filtering:** Single-table multi-tenant indexes risk leaks on one omitted `WHERE` clause (`A14`) and contaminate cross-tenant BM25 statistics. Isolate tenants via dedicated collections or Postgres partitioning with `FORCE ROW LEVEL SECURITY`.
- **Selective-filter HNSW recall collapse:** HNSW graphs break when restrictive ACLs reject >95% of global neighbors. Mitigate with HNSW pre-filtering (bitmap/ACORN traversal), higher `ef_search` over-fetching verified by PDP caches (`F08`), or physically split `HR/M&A` vs `all_staff` tiers.

## Step 6 · Residual risk & trade-offs

- **Group explosion, Graph `429` throttling, & explicit-Deny fidelity:** Reconciling nested AD/Okta groups (`10,000+` folders) and explicit `Deny` overrides cannot hit live Graph APIs uncached per query. Combine physical sensitivity-tier splits, dual vector+BM25 predicates, CDC webhooks, and a **30–120s batched PDP cache failing closed on `429`**.
- **Aggregate inference, operational readiness & phased rollout (`D13`, `D15`, `S00`, `ASP-X07`):** Exclude raw salary rows from broad corpora. Frame **Day-1** as a **`S00` Private-Data PoC** (`internal all_staff corpus with zero restricted HR/M&A docs, ZDR/PrivateLink + [P0] pre-retrieval ACLs`), add ReBAC PDP group cache + dual ACL parity by **Day-30**, and automate CDC compaction/GDPR deletion SLAs by **Day-90**. Wire **`D13` Tier-A/C kill switches** (`drop external connectors / static portal fallback`), **`K30` audit logs**, and **`ASP-X07` Tier-3 GA LRR (`N >= 100` + Customer Gold Dataset + Privacy/Legal & CISO sign-off)**.

</details>

## Hard edge cases & design trade-offs

1. **Parent–child chunk inheritance:** Splitting a restricted PDF (`HR_Bonus.pdf`) into 200 sub-chunks must copy parent ACLs atomically onto **every** chunk — an orphaned chunk lacking `acl=["hr"]` leaks silently (`L10`).
2. **Deletion lag, snapshot `CMEK` & offline vector hardening:** Deleting a source doc rarely purges bytes immediately — CDC has lag, ANN engines hold deleted vectors inside immutable segments until **segment compaction / `VACUUM`**, and snapshots persist until **backup TTL expiration**. Exclude deleted IDs via live metadata predicates immediately, encrypt all vector snapshots/object buckets with **`CMEK` envelope keys** + **cross-account snapshot-sharing IAM denies**, and encrypt CDC/embedding staging pipelines (`preventing offline Vec2Text or snapshot ACL bypasses`, `D15`).
3. **UI Markdown beacon exfiltration (`B11`, `A05`):** Even internal HR answers must strip dynamic external `![](https://...)` images (`K21`), returning clickable internal Intranet portal links only.
4. **Blue/green embedding-model & chunker cutovers (`D12`, `D15`):** Upgrading an embedding model or chunking strategy breaks vector cosine comparability across historical chunks. Provision a parallel shadow collection (`2×` index storage capacity), dual-write CDC updates, verify ACL/tombstone parity & retrieval recall against a customer gold dataset (`K29`), and perform an atomic collection-alias swap (`never mixed-model queries or partial in-place overwrite`).

## Further reading

- [P04 · Embeddings & RAG](../02-how-ai-and-agents-work/P04-embeddings-and-rag.md) · [F08 · Authorization models](../01-security-fundamentals/F08-authorization-models.md)
- [D08 · Securing RAG & memory](../07-defenses/patterns/D08-securing-rag-and-memory.md) · [D15 · Data governance for AI](../07-defenses/operating/D15-data-governance.md)
- [Lab L10 · RAG corpus poisoning & ACL leaks](../labs/L10-rag-poisoning/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S03 · Design a coding agent that runs in CI](S03-ci-coding-agent.md) · [📚 Part 8](README.md) · [Next: S05 · Design a customer-support agent that can issue refunds ➡](S05-refund-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
