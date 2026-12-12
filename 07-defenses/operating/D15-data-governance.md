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

    D["🟪 Enterprise / Customer Data"] --> C["🟨 Data Classification Tier:<br/>Public | Internal | Confidential | Restricted"]:::control
    C -->|"Restricted keys (K19)"| V["🔒 Secrets Vault ONLY<br/>(Never enter weights/prompts/logs)"]:::trusted
    C -->|"Confidential / PII (S04)"| R["🗄️ Tenant-Isolated RAG Index<br/>per-caller ACLs + PII scrub + TTL"]:::trusted
    C -->|"Approved public/synthetic corpus"| T["🧠 Fine-Tuning Pipeline<br/>with dedup + training opt-out (K28)"]:::trusted
```

## How it works

1. **Classify & partition before ingestion (never train everything together):** Separate **Secret credentials** (`vault-only, K19`), **Restricted tenant PII/HR data** (`RAG with pre-retrieval ACLs + RLS only, never base fine-tuning`), **Internal workspace docs** (enterprise endpoints with zero data retention), and **Public data**.
2. **Isolate tenants across indexes, KV prefix caches & memory (`A14`, `S04`):**
   - **Vector, lexical & cache partitioning:** Enforce strict `tenant_id` partitioning and Postgres `FORCE ROW LEVEL SECURITY` across vector DBs, semantic caches, Redis pools (`redis-py`), and agent memory (`D08`), verified in CI.
   - **Inference KV / prefix caches:** On `vLLM APC` or `SGLang RadixAttention`, have the **authenticated gateway strip and overwrite client-supplied `cache_salt` and `prompt_cache_key` fields server-side** from verified `(tenant_id, acl_tier)` claims with strict length caps (or disable APC across mixed-ACL pools) so spoofed/multi-MB salts, timing, or eviction never leak prefixes (`F17`, `M04`).
   - **Static multi-tenant LoRA authorization (`A17`):** When serving multiple fine-tuned adapters (`--lora-modules`), enforce `(tenant_id, allowed_models)` ACLs at the gateway on `"model": "<lora>"`, filter `GET /v1/models` per caller, and isolate confidential LoRAs onto separate serving pools if adapter-extraction timing is in scope.
3. **Separate Training Opt-Out, Zero Data Retention (`ZDR`) & VPC-Private Endpoints:**
   > [!CAUTION]
   > **No training ≠ Zero Data Retention (`ZDR`).** Commercial APIs that disable model training by default still retain prompts and completions on vendor storage for **14–30 days** for abuse monitoring unless a contractual `ZDR` addendum is executed.

   - **Contractual `ZDR` side effects:** Execute a `ZDR` addendum when disk persistence is prohibited, and test disabled features (`Batch API`, server-side `Threads`/`Assistants` stores, and persistent prompt caches).
   - **VPC-private inference, intra-jurisdiction failover & endpoint policies (`FB` guard):** Route via **AWS Bedrock (`PrivateLink`)**, **GCP Vertex AI (`Private Service Connect`)**, or **Azure OpenAI (`VNet Private Endpoint`)** paired with **VPC Endpoint Policies (`aws:PrincipalOrgID` / `ResourceArn`)** so compromised workloads inside the VPC cannot exfiltrate prompts to external accounts. Distinguish prohibited cross-jurisdiction spillover from **approved intra-jurisdiction active-active failover (`e.g. eu-central-1 <-> eu-west-1` matching ZDR, PrivateLink, and multi-region KMS keys)** so capacity spikes do not cause `429` outages.
   - **`BYOK`/`CMEK` scope, blast radius & subprocessors:** Understand what customer-managed keys actually isolate — binding a **shared multi-tenant vector index** to one cluster KMS key lets a single key revocation take down every tenant, and per-tenant keys cannot encrypt raw float32 embeddings without breaking ANN search. True per-tenant **`BYOK` crypto-shredding** requires **Topology 2 single-tenant isolation** or **application-layer per-tenant DEKs wrapping text/metadata payloads (`S10`) paired with physical vector deletion + compaction (`S04`)**. Require matching ZDR/BAA terms on hosted embedders, rerankers, and tracing SaaS (`ASP-X07 §3`).
   - **Cross-border & automated decisions:** Govern **GDPR Art. 22** human review (`S04`/`S05`), **GDPR Art. 35 `DPIA`** triggers, Standard Contractual Clauses (`SCCs`) (`D16`), and Shadow AI DLP (`D14`, `S08`, `F20`).
4. **Minimize log retention, encrypt snapshots & handle deletion lag (`K30`):**
   - **Telemetry scrubbing & short TTLs:** Never store raw prompt/response dumps or secrets in analytics indices (`DeepSeek`, `Moltbook`) — mask PII/tokens pre-log (`K19`) and enforce short retention TTLs (`7–30 days`).
   - **Snapshot `CMEK` & offline vector risks:** Encrypt vector DB backups and object snapshots (`Qdrant`/`Milvus`/`pgvector`) with dedicated **`CMEK` envelope keys**, enforce explicit cross-account snapshot-sharing IAM denials, and secure CDC/embedding staging queues in transit (`blunting offline dump & Vec2Text inversion`).
   - **Deletion lag SLA:** Account explicitly for CDC sync lag, vector segment compaction / Postgres `VACUUM` reclamation, and backup snapshot TTLs in erasure workflows (`S04`).
   - **Quantum-resilient transport & `AES-256` custody (`F23`):** Because training corpora, vector stores, and `WORM` forensic vaults hold `5–30+` year retention horizons (`HNDL`), enable hybrid `X25519MLKEM768` TLS ([`RFC 10024`](https://datatracker.ietf.org/doc/rfc10024/)) on ingestion relays / PrivateLink links alongside **`AES-256` `CMEK`** encryption ([F23](../../01-security-fundamentals/F23-post-quantum-cryptography.md)).

### Four Deployment Topologies: SaaS vs. Single-Tenant VPC vs. Hybrid BYOC vs. Air-Gapped

When enterprise procurement asks *"how isolated is our data?"* (`S04`, `S08`), choose cleanly among four hosting patterns — and for **Topology 1/2 deployments syncing behind-firewall sources (`SharePoint`, `Okta`, `SAP` on-prem)**, place an **outbound-only Customer Connector Relay** (mTLS/PrivateLink Endpoint Service with backfill rate throttling) inside customer networks rather than opening inbound corporate firewall ports:

| Topology | Isolation & KV/vector boundary | Key custody (`BYOK`) & inference egress | Upgrade velocity & TCO | Best fit / regulatory trigger |
|---|---|---|---|---|
| **1 · Multi-Tenant Logical SaaS** | Shared compute + logical `tenant_id` namespaces / `FORCE RLS` + per-tenant KV `cache_salt` | Vendor KMS keys; shared regional egress unless pinned per tenant | Fastest SaaS upgrades; lowest unit TCO | Commercial B2B SaaS without sovereign residency or customer-VPC mandates |
| **2 · Single-Tenant Dedicated VPC / Cloud Account** | Physically isolated vector DB, Redis, & dedicated GPU/API tenant endpoints per customer | Dedicated customer-managed cloud KMS (`CMEK`) + `PrivateLink`/`PSC` | Automated IaC updates; moderate infra cost | Enterprise infoSec (`HIPAA`/`FINRA`/enterprise `S04`) prohibiting shared DBs or KV caches |
| **3 · Hybrid `BYOC` (`Bring Your Own Cloud`)** | Vendor control plane orchestrates deploys; **all prompts, vectors, & PrivateLink inference stay inside Customer VPC** | Full Customer `BYOK`/IAM custody (`data never enters vendor cloud account`) | Slower releases (`customer change windows`); moderate/high SRE cost | Banks, defense contractors, strict EU sovereignty rejecting external SaaS prompt storage |
| **4 · Air-Gapped On-Premises** | Physically disconnected cluster running self-hosted open weights (`vLLM`/`TGI`) + local registries (`Harbor`/`ORAS`) | Local HSM / hardware TPM + offline container/model mirror (`K25`) | Slowest manual releases; highest GPU CAPEX/ops cost | Classified government, ICS/OT, and regulated clinical cores |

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

- [A14 · Sensitive information disclosure](../../04-attack-classes/A14-sensitive-information-disclosure/README.md) · [M03 · Privacy attacks](../../05-classic-ml-attacks/M03-privacy-attacks.md) · [F23 · Post-quantum cryptography & AI](../../01-security-fundamentals/F23-post-quantum-cryptography.md)
- [D08 · Securing RAG & memory](../patterns/D08-securing-rag-and-memory.md) · [S04 · Enterprise RAG design](../../08-system-design/S04-enterprise-rag.md) · [S14 · Multi-tenant LLM serving platform](../../08-system-design/S14-llm-serving-platform.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D14 · AI supply-chain program](D14-ai-supply-chain-program.md) · [📚 Part 7C](README.md) · [Next: D16 · Standards & governance map ➡](D16-standards-map.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
