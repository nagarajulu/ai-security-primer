<!-- asp:meta id=D15 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Data governance for AI

> **ASP-D15** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**AI systems multiply the blast radius of weak data hygiene (`A14`, `M03`):** data pasted into shadow chatbots (**Samsung**, Apr 2023), cross-tenant cache mix-ups (**ChatGPT `redis-py`**, **Asana MCP**), unauthenticated log stores (**DeepSeek ClickHouse**, **Moltbook Supabase**), and fine-tuned customer records (`M03`) leak secrets years after collection. Strong **AI Data Governance** enforces **data classification before prompt/RAG ingestion, strict tenant isolation at every cache/index layer, zero-retention provider contracts, and keeping raw secrets out of weights & logs (`D08`, `K19`)**.

## 🧠 Everyday analogy

Think carefully before grinding confidential legal letters into a concrete foundation: once mixed into concrete (`fine-tuned weights` or an unpartitioned vector index), you cannot pick individual pages back out for a FOIA request or customer deletion (`GDPR Right to Erasure`). Keep sensitive data **partitioned in labeled filing cabinets (`ACLs + RAG + tenant keys`)**, never mixed together.

## The picture

```mermaid
flowchart LR
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    D["🟪 Enterprise / Customer Data"] --> C{"🟨 Data Classification Tier:<br/>Public | Internal | Confidential | Restricted"}:::control
    C -->|"Restricted keys (K19)"| V["🔒 Secrets Vault ONLY<br/>(Never enter weights/prompts/logs)"]:::trusted
    C -->|"Confidential / PII (S04)"| R["🗄️ Tenant-Isolated RAG Index<br/>per-caller ACLs + PII scrub + TTL"]:::trusted
    C -->|"Approved public/synthetic corpus"| T["🧠 Fine-Tuning Pipeline<br/>with dedup + training opt-out (K28)"]:::trusted
```

## How it works

1. **Classify & partition before ingestion (never train everything together):** Separate **Secret credentials** (`vault-only, K19`), **Restricted tenant PII/HR data** (`RAG with pre-retrieval ACLs + RLS only, never base fine-tuning`), **Internal workspace docs** (enterprise endpoints with zero data retention), and **Public data**.
2. **Isolate tenants across indexes, caches, KV prefix caches & memory (`A14`, `S04`):** Audit **vector databases, semantic response caches, inference engine KV / prefix caches (`vLLM APC` / `SGLang RadixAttention` — enforce per-tenant/ACL-tier `cache_salt` or dedicated prefill pools, or disable APC across mixed-ACL workloads so cache-hit timing, eviction, or KV quantization leakage never exposes secret system/RAG prefixes, `F17`, `M04`), Redis session pools (`redis-py` lesson), and agent memory (`D08`)** for strict `tenant_id` partitioning & `FORCE ROW LEVEL SECURITY` verified in CI.
3. **Configure zero-retention & training-data opt-out programmatically:** Route corporate traffic solely over enterprise AI endpoints/BAAs guaranteeing inputs and completions are **excluded from vendor model training** (`DP-01 Samsung`), enforcing enterprise DLP, CASB/SWG, and unsanctioned-SaaS controls ([D14](D14-ai-supply-chain-program.md), [S08](../../08-system-design/S08-mcp-gateway.md), [F20](../../01-security-fundamentals/F20-logging-detection-ir.md)) for shadow AI tools.
4. **Minimize log retention & handle deletion propagation honestly (`K30`):** Do not store unbounded raw prompt/response dumps in public ClickHouse or analytics DBs (`DeepSeek`, `Moltbook`) — mask secrets/PII before writing (`K19`), apply short retention TTLs (`7–30 days`), and account explicitly for **CDC sync lag, vector segment compaction / Postgres `VACUUM` reclamation, and backup snapshot TTLs** in deletion SLAs (`S04`).

### Exact vs. approximate machine unlearning (`SISA` vs. `RMU`)

Once confidential or regulated data enters model weights, **exact machine unlearning** (`SISA` — Bourtoule et al., [`arXiv:1912.03817`](https://arxiv.org/abs/1912.03817)) shards training data and checkpoints so a deleted record triggers retraining only its affected shard; by contrast, **approximate unlearning** (`RMU` / representation scrubbing — [`arXiv:2403.03218`](https://arxiv.org/abs/2403.03218)) perturbs weights post-hoc without strict mathematical guarantees and remains fragile against lightweight fine-tuning relearning (`M06`). For regulated tenant data, keep records in **ACL-gated RAG (`D08`)** rather than relying on post-hoc weight unlearning.

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Classic data-loss prevention (`DLP`), GDPR data minimization, and multi-tenant SaaS database isolation (`tenant_id` scoping + encrypted logs).
- **Why it matters for AI & agents:** AI platforms encourage building giant "universal company brains" — pooling Slack, Gmail, HR Drive, and Jira into one shared vector index and prompt-trace bucket (`A12`, `A14`). Governance prevents that unification from turning one weak prompt or bug into an org-wide breach (`Asana MCP`).

## Common misconceptions

- **"Deleting a row from Postgres removes it from our fine-tuned AI model."** → False. Removing source rows does not erase memorized weights (`M03`), and approximate weight unlearning (`RMU`) can be undone by small downstream fine-tunes (`M06`). Keep mutable/sensitive tenant data in **ACL-filtered RAG (`D08`)** with CDC tombstone propagation across vector compactions and backup TTLs.
- **"Vector caches (like semantic prompt caches) don't need tenant keys because they only match similar questions."** → False. **Default to disabling cross-user semantic response caching on ACL-restricted corpora (`S04`).** Where used on single-tenant or homogeneous ACL tiers, key by `(tenant_id, user_id)`, store exact cited `doc_id`s + `acl_version`/`content_hash`, and re-verify live ACLs on every cache hit.
- **"Internal telemetry/eval databases don't require strict auth because users don't query them directly."** → False. Exposed observability stores (`DeepSeek ClickHouse`, `Moltbook Supabase`, `38 TB SAS`) routinely become the highest-volume breaches (`A14`).

## ✅ Check yourself

<details><summary>Question 1: Why should HR or customer-specific records live in ACL-filtered RAG (`D08`) rather than fine-tuned model weights (`M03`)?</summary>

Fine-tuned weights cannot enforce per-user access controls (`ACL` updates) or instantaneous compliance deletion (`GDPR` / offboarding), whereas RAG vector indexes enforce live `tenant_id` & `user_role` filters on every query (`S04`).

</details>

<details><summary>Question 2: What critical tenant-isolation trap sits inside "semantic response caching" (`LLM cost optimization`)?</summary>

A global semantic cache keyed solely on question embeddings leaks private answers generated for an authorized executive or Tenant A straight to unauthorized Tenant B asking a similar phrasing unless partitioned strictly by `tenant_id` + permission set.

</details>

<details><summary>Question 3: Which two controls prevent telemetry databases from turning into breach headlines like `DeepSeek` or `Moltbook`?</summary>

1. Enforce strict authentication, VPC private networking, and zero public DB ports (`A17`). 2. Scrub/redact PII and secret tokens **before** logs leave the harness (`K19`, `K30`) with short TTL retention policies.

</details>

## Further reading

- [A14 · Sensitive information disclosure](../../04-attack-classes/A14-sensitive-information-disclosure/README.md) · [M03 · Privacy attacks](../../05-classic-ml-attacks/M03-privacy-attacks.md)
- [D08 · Securing RAG & memory](../patterns/D08-securing-rag-and-memory.md) · [S04 · Enterprise RAG design](../../08-system-design/S04-enterprise-rag.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D14 · AI supply-chain program](D14-ai-supply-chain-program.md) · [📚 Part 7C](README.md) · [Next: D16 · Standards & governance map ➡](D16-standards-map.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
