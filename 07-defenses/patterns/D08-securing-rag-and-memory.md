<!-- asp:meta id=D08 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Securing RAG & memory

> **ASP-D08** · 🟡 201 · Family: data & state isolation · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Your retriever is part of your authorization system (`F08`), and your agent's long-term memory is a writable privilege store (`A13`).** Securing RAG and memory splits into two non-negotiable rules: **filter document ACLs inside the search query *before* chunks ever reach the prompt** (coupled with chunk provenance tracking), and **write-gate persistent memory** so untrusted inputs never plant standing rules across sessions (`L10`, `L11`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Docs["🗄️ Mixed Vector Store<br/>(verified internal + external / ACLs)"]:::secret --> RetGate["🟨 1 · Pre-Retrieval ACL Filter<br/>2 · Attach Provenance Labels (K13)<br/>3 · Quarantine External Directives (L10)"]:::control
    RetGate -->|"Tagged chunks + taint flag"| Agent["🧠 Agent Session"]:::trusted
    Agent -->|"proposes save_memory(k, v)"| MemGate["🟨 4 · Untrusted Write-Gate +<br/>Sensitive-Key Quarantine Queue (L11)"]:::control
    MemGate -->|"Clean direct user pref"| Active["🟩 Active Memory Store"]:::trusted
    MemGate -->|"From untrusted turn / routing key"| Review["📋 Pending Human Review Queue"]:::untrusted
    linkStyle 0,3 stroke:#1a7f37,stroke-width:2px
```

## How it works

### 1 · Pre-retrieval ACL enforcement & provenance labels (RAG, `Lab L10`)

1. **Enforce physical tenant partitioning & pre-retrieval ACLs (`Lab L10`, `S04`):** Never retrieve confidential HR/finance docs into prompt context and ask the LLM "only share if caller is in finance" (`T02`, `S04`). Physically isolate tenants and sensitivity tiers where possible (separate vector collections/partitions + `FORCE ROW LEVEL SECURITY` + separate BM25 lexical statistics), push flattened caller group/principal predicates *before* scoring across both vector and BM25 indexes, and verify over-fetched candidates via batched short-TTL ReBAC PDP checks (`respecting explicit Deny > Allow overrides and nested AD/IdP groups, and failing closed on upstream 429/timeout`) (`F08`).
2. **Track & propagate chunk provenance (`K13`):** Store an immutable `provenance` tier (`verified_internal` vs `untrusted_community` / `external_crm`) per document. When any lower-trust document matches, strip untrusted directives, mark `"untrusted"` onto session state (`SessionState`), and lock sensitive reads and external sinks automatically (`D04`, `L10`).
3. **Guard ingestion & compaction pipelines (`D15`):** Deduplicate, hash-log, propagate deletions across vector segment compactions / `VACUUM`, and monitor sudden embedding-similarity spikes on newly uploaded external docs (`PoisonedRAG`, `A12`).

### 2 · Write-gated memory & quarantine review queues (`Lab L11`)

1. **Forbid silent writes during untrusted turns:** Whenever `UNTRUSTED` data entered the current session (`web`, `email`, `community RAG`), block `save_memory` calls automatically rather than letting one email mutate tomorrow's clean Session 2 prompt (`SpAIware`, `L11`).
2. **Enforce key/content sensitivity rules + review queues:** Keys affecting routing or standing behavior (`auto_bcc`, `forward_to`, `rule`) and values containing URLs, addresses, or instruction phrasing go into a **`pending_review` quarantine queue** requiring out-of-band human review, while harmless direct preferences (`"Remember my preference: use bullet points"` inside an untainted user turn) save smoothly.
3. **Tag memory records with provenance & guard async consolidation (`S10`):** Store `{tenant_id, user_id, provenance, source_session_id, created_at, expires_at}` per memory record and apply monotonic taint inheritance inside async background memory consolidation workers (`Mem0`/`Zep` jobs) so untrusted turns are never laundered into verified facts.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Cross-tenant RAG document leaks (`Slack AI` / multi-tenant HR breaches, `S04`) & community RAG hijacks (`L10`) | False facts written intentionally by an **authorized verified internal contributor** with legitimate ACL write permissions (trust source curation) |
| Cross-session Day-1 -> Day-2 memory time-bombs (`SpAIware`, `CVE-2026-41713`, `L11`) | In-session prompt injection against read-only external email unless paired with `K01`, `D04`, or `K07` |

## Costs & trade-offs

- **Permission sync, explicit-Deny, & Graph API rate limits:** Reconciling enterprise ACL groups (`Drive`, `SharePoint`, `Confluence`, `Jira`, `Okta`/nested AD) across both dense vector and BM25 lexical indexes requires batched CDC/webhook invalidation plus short-TTL (`30–120s`) PDP group caching. Uncached per-chunk live SaaS checks hit `HTTP 429` limits under load; missing explicit-`Deny` precedence or failing open on timeout leaks restricted chunks (`S04`).
- **Taint conservatism:** Blocking all memory updates after any untrusted read guarantees safety (`L11`) at the cost of asking users to confirm preferences in a fresh untainted chat or review queue (`S10`).

## Where it comes from

- **Attacks:** Zou et al. (`PoisonedRAG`, `arXiv:2402.07867`, USENIX Sec 2025), Rehberger (`SpAIware`, Sep 2024), `ForcedLeak` (`B11`), `EchoLeak` (`B01`), `Spring AI CVE-2026-41713`.
- **Classic analogs:** Database row-level security (`F08`), integrity taint propagation (`K13` Biba / IFC), and quarantine queues.

## Related techniques

- [A12 · RAG poisoning](../../04-attack-classes/A12-rag-poisoning/README.md) · [A13 · Memory & context poisoning](../../04-attack-classes/A13-memory-context-poisoning/README.md)
- [S04 · Enterprise RAG design](../../08-system-design/S04-enterprise-rag.md) · [S10 · Long-term memory design](../../08-system-design/S10-long-term-memory-agent.md)
- **Break-and-Fix labs:** [L10 · RAG poisoning](../../labs/L10-rag-poisoning/README.md) · [L11 · Memory time-bomb](../../labs/L11-memory-time-bomb/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D07 · Securing MCP](D07-securing-mcp.md) · [📚 Part 7A](README.md) · [Next: D09 · Securing coding agents & AI in CI ➡](D09-securing-coding-agents.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
