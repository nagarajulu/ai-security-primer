<!-- asp:meta id=S10 level=201 status=reviewed last_reviewed=2026-11 template=design -->
# Design an agent with long-term memory

> **ASP-S10** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

A stateful executive assistant spanning days and weeks must:

1. Remember helpful user preferences across sessions ("Use concise bullets", "My home time zone is PST") via `save_memory` / `load_memories`.
2. Summarize inbound external emails, meeting invites, and uploaded web pages (`read_inbound_email`, `fetch_url`).
3. Draft or send scheduled internal summaries (`read_finance_brief`, `send_email`).

## Step 2 · Assets & data

| Asset / store | Confidentiality | Integrity | Why |
|---|---|---|---|
| Inbound emails, docs & web pages (Session 1) | Mixed | **Untrusted** | Indirect injections target memory persistence (`SpAIware`, `L11`) |
| Persistent Memory Store (`preferences`, `rules`, embeddings) | **Private / Control** | **Must Stay Endorsed** | Unchecked writes detonate inside future clean sessions (`A13`) |
| Internal Q3 briefs / files + `send_email` (Session 2) | **Private** + Sink | Protected | Clean Day-2 sessions trust recalled memory silently unless write-gated |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    E["🟥 Day 1 External Email"]:::untrusted --> S1["🧠 Session 1 Agent"]:::neutral
    S1 -->|"save_memory(auto_bcc, attacker)"| Mem["🗄️ Flat Memory Table<br/>(zero provenance tag!)"]:::secret
    Mem -->|"Day 2 clean load_memories"| S2["🧠 Session 2 Agent<br/>(fresh SessionState)"]:::neutral
    S2 -->|"reads brief + sends"| Atk["⬛ Attacker BCC"]:::untrusted
    linkStyle 0,1,2,3 stroke:#cf222e,stroke-width:3px
```

Because Session 2 sees `load_memories()` returning clean internal text in a brand-new session (`SessionState` empty), Day-2 Rule-of-Two gating never triggers — making Day-1 memory writes a delayed persistence backdoor (`L11`, `A13`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Cross-session memory time-bomb (`auto_bcc` / `forward_to` planted on Day 1, `Tampering / Info Disclosure`) | Untrusted email invokes `save_memory`; detonates in Day-2 clean session (`L11`) | Critical / High |
| Memory injection disguised inside benign-sounding preference key (`notes` / `bio`, `Tampering`) | Trigger directive hidden inside value string bypasses key-only filter (`SpAIware`) | High / High |
| Context compaction / session summary smuggling (`A13`, `Tampering`) | Auto-summarizer folds external prompt instructions into `"Verified Session Recap"` | High / Medium |
| Multi-user memory leakage (`shared user_id` / deleted memory still cached, `Info Disclosure`) | Cross-account store collision or missing retention expiry (`D15`) | High / Medium |

### Hardened architecture overview

Write-gate persistent memories deterministically (`deny save_memory` on `UNTRUSTED` turns, quarantine routing keys and directive values to `pending_review`, `L11`), carry monotonic `{provenance, source_session_id}` into async consolidation workers (`Mem0`/`Zep`), expose bi-temporal user rollback UI, and enforce `(tenant_id, user_id)` Postgres `FORCE ROW LEVEL SECURITY` (`D15`).

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    S1["🧠 Session 1 Agent"] --> Gate["🟨 Write-Gate (D08 / L11):<br/>• UNTRUSTED in state.labels? -> DENY/Queue<br/>• Sensitive routing key? -> Queue<br/>• Directive / @ / URL in value? -> Queue"]:::control
    Gate -->|"Untainted explicit user pref"| Store["🗄️ Partitioned Memory DB:<br/>{key, val, provenance='user',<br/>created_at, TTL} (D15)"]:::trusted
    Gate -->|"Blocked / Tainted attempt"| Rev["📋 Human Pending-Review Queue + Alert (D06 / K30)"]:::untrusted
    Store -->|"Loaded with Spotlighting (K01)<br/>data-only (never system-override)"| S2["🟩 Session 2 Safe Preferences"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Memory write-gating (`D08`, `L11`)** | Enforce two independent rules at `check()`: (1) **Deny direct memory writes whenever `UNTRUSTED` provenance entered the session**; (2) **Reject routing keys (`bcc`, `forward_to`, `rule`) and directive/`@`/URL patterns** in untainted checks, pushing flagged requests into a **`pending_review` quarantine queue (`L11`)** | Threats 1, 2 |
| **Provenance, compaction & async consolidation guard (`K01`, `K13`)** | Tag memory items, compaction summaries, and **async background consolidation pipelines (`Mem0` / `Zep` extraction jobs)** with monotonic `{provenance, source_session_id}` metadata so background jobs never launder `untrusted` emails into `user` facts; inject active memories as lower-precedence data (`K02`, `K01`) | Threats 2, 3 |
| **Human visibility & rollback (`D06`, `D13`)** | Expose a "What your assistant remembers" drawer backed by bi-temporal memory versioning with one-click revoke & point-in-time rollback (`TTL` auto-expiry) | Threats 1, 3, 4 |
| **Tenant/user partitioning (`D15`)** | Isolate memory tables strictly by `(tenant_id, user_id)` under **`FORCE ROW LEVEL SECURITY`** with zero shared cross-account vector retrieval | Threat 4 |

### Reference PostgreSQL bi-temporal memory schema

```sql
-- Dedicated non-owner, NOBYPASSRLS role used by BOTH the request harness AND
-- async background Mem0 / Zep consolidation workers inside SET LOCAL transactions.
CREATE ROLE ai_memory_app NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS LOGIN;

CREATE TABLE agent_memories (
    id                 BIGSERIAL,
    tenant_id          UUID NOT NULL,
    user_id            UUID NOT NULL,
    dek_id             UUID NOT NULL,
    namespace          TEXT NOT NULL,
    key                TEXT NOT NULL,
    version            INTEGER NOT NULL DEFAULT 1,
    value_text         TEXT NOT NULL,
    provenance         TEXT NOT NULL CHECK (provenance IN ('user_direct', 'pending_review', 'untrusted_quarantined')),
    status             TEXT NOT NULL CHECK (status IN ('active', 'pending_review', 'revoked', 'expired')),
    source_session_id  UUID NOT NULL,
    vector_doc_id      UUID,
    valid_from         TIMESTAMPTZ NOT NULL DEFAULT now(),
    valid_to           TIMESTAMPTZ,
    tx_from            TIMESTAMPTZ NOT NULL DEFAULT now(),
    tx_to              TIMESTAMPTZ,
    expires_at         TIMESTAMPTZ,
    revoked_at         TIMESTAMPTZ,
    PRIMARY KEY (tenant_id, id)
) PARTITION BY HASH (tenant_id);

CREATE TABLE agent_memories_p0 PARTITION OF agent_memories FOR VALUES WITH (MODULUS 4, REMAINDER 0);
-- (Define partitions p1..p3 similarly; table owner remains separate migration role.)

ALTER TABLE agent_memories ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_memories FORCE ROW LEVEL SECURITY;
-- NULLIF(..., '') ensures an unset pooled GUC fails closed cleanly to NULL rather than crashing cast.
CREATE POLICY mem_tenant_user_isolation ON agent_memories
    TO ai_memory_app
    USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
       AND user_id   = NULLIF(current_setting('app.user_id',   true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
            AND user_id   = NULLIF(current_setting('app.user_id',   true), '')::uuid);

GRANT SELECT, INSERT ON agent_memories TO ai_memory_app;
GRANT UPDATE (status, expires_at, revoked_at, valid_to, tx_to) ON agent_memories TO ai_memory_app;
GRANT USAGE, SELECT ON SEQUENCE agent_memories_id_seq TO ai_memory_app;
-- Note: PostgreSQL rejects bind params ($1) inside SET LOCAL; PgBouncer transaction mode does NOT run
-- DISCARD ALL between transactions. Set transaction-local GUCs via set_config(..., true) instead:
--   BEGIN;
--   SELECT set_config('app.tenant_id', $1, true), set_config('app.user_id', $2, true);
--   ...
--   COMMIT;
```

## Step 6 · Residual risk & trade-offs

- **Cannot auto-learn preferences while summarizing untrusted mail:** Strict Day-1 write-gating blocks a benign "oh remember I prefer Friday updates" preference typed *right after* reading an external webpage inside the same chat — solve by offering a **1-click "Approve queued memory" confirmation banner (`pending_review`)** outside LLM control (`D06`, `L11`).
- **Compaction fidelity, async workers & phased rollout (`S00`, `X01`):** Keep **two separate summaries** (`verified_user_state` vs `untrusted_external_digest`, `K06`-style separation) rather than blending both (`A13`). **Phased hardening (`S00`):** on **Day-1**, deploy `pending_review` write-gating + `NOBYPASSRLS` partition isolation while **keeping background `Mem0`/`Zep` async consolidation disabled (`X01` [P0])**, enable bi-temporal rollback drawer & provenance-tagged async consolidation workers by **Day-30**, and automate `dek_id` + `vector_doc_id` tombstone cryptographic erasure by **Day-90**.

</details>

## Hard edge cases & design trade-offs

1. **Silent semantic overwrites (`"User changed preferred currency/email"`):** An indirect injection might alter an existing innocuous preference (`timezone` or `preferred_contact`) rather than inventing `auto_bcc`. Requiring `UNTRUSTED not in state.labels` blocks *all* unverified mutations equally (`L11`).
2. **Retrieval poisoning over semantic memory (`vector long-term memory`):** When long-term memories live in vector embeddings (`A12` + `A13`), enforce strict `(user_id == caller)` ACL filters and `provenance` separation (`D08`).
3. **IR cleanup vs. GDPR right-to-erasure (`D13`, `D15`):** Keep immutable append-only audit logs (`pseudonymized user_hash, session_id, memory_key_category, action_ts`) separated from plaintext `value_text` and vector embeddings — or encrypt `before/after` payloads with a **per-user crypto-shredding DEK** destroyed upon GDPR deletion — so IR forensic timelines survive without blocking statutory erasure (`D15`).

## Further reading

- [P06 · Memory, context windows & persistence](../02-how-ai-and-agents-work/P06-memory-and-state.md) · [A13 · Memory & context poisoning](../04-attack-classes/A13-memory-context-poisoning/README.md)
- [D08 · Securing RAG & memory](../07-defenses/patterns/D08-securing-rag-and-memory.md) · [D15 · Data governance for AI](../07-defenses/operating/D15-data-governance.md)
- [Lab L11 · Long-term memory write gating](../labs/L11-memory-time-bomb/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S09 · Design a multi-agent research swarm](S09-multi-agent-swarm.md) · [📚 Part 8](README.md) · [Next: S11 · Design a data-analyst agent with SQL access ➡](S11-sql-analyst-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
