<!-- asp:meta id=A14 level=101 status=reviewed last_reviewed=2026-11 template=attack -->
# Sensitive information disclosure

> **ASP-A14** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** data leakage · broken multi-tenancy · plaintext secrets in logs · 🏷️ **Framework IDs:** LLM02:2025, ASI03, A01:2021

## TL;DR

**OWASP `LLM02:2025` (Sensitive Information Disclosure)** covers every failure where confidential user data, tenant records, API keys, or proprietary training corpora escape authorization boundaries through an AI system. In production, the biggest breaches rarely use exotic jailbreaks: they come from **multi-tenant cache bugs, over-scoped MCP connectors, secrets stuffed into prompts, and exposed backend databases**. Keep secrets **out of model context ([K19](../../07-defenses/techniques/K19-secret-brokering.md))**, enforce **tenant ACLs in storage ([D15](../../07-defenses/operating/D15-data-governance.md))**, and gate outputs.

## 🔁 Classic analog

Sensitive information disclosure is classic **broken access control (`OWASP A01`) + leaky error/debug dumps**: pasting customer secrets into third-party SaaS logs mirrors shipping debug telemetry with `Authorization` headers, while cross-tenant cache/index mix-ups repeat classic shared-cache bugs (`redis-py` cross-user leaks) where key scoping was missing or broken under load.

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    SEC["🟪 Secrets / Other Tenant PII"]:::secret --> Gate["🟨 Secret Broker +<br/>Tenant Isolation (K19 / D15)"]:::control
    Gate -->|"Without isolation: raw keys in prompt / shared index"| LLM["🧠 Model Context + Traces"]:::untrusted
    LLM -->|"Prompt leakage / cross-tenant cache / logs"| ATK["⬛ Unauthorized User / Public DB"]:::attacker
    linkStyle 1,2 stroke:#cf222e,stroke-width:3px
```

Once a secret enters the LLM context window — or a shared vector index without tenant filters — asking the model "don't reveal it" is not an enforceable boundary (`T02`); secrets must stay **outside** the model window (`K19`).

### 2 · Multi-channel disclosure paths

```mermaid
sequenceDiagram
    autonumber
    participant App as ⚙️ AI Backend / Cache / DB
    participant LLM as 🧠 Context Window
    actor Atk as ⬛ External User / Attacker

    rect rgb(255, 244, 244)
        Note over App,LLM: Path A: Secrets loaded into context
        App->>LLM: Injects raw API key or unmasked DB row into prompt
        Atk->>LLM: Coaxes output or triggers indirect leak (L20)
        LLM-->>Atk: Echoes token verbatim
    end
    rect rgb(245, 248, 255)
        Note over App,Atk: Path B: Infrastructure / tenant bypass
        Atk->>App: Queries unauthenticated DB or cross-tenant MCP cache
        App-->>Atk: Dumps other organizations' tokens, emails, or logs
    end
```

## Variants

| Variant | Root weakness | Production example |
|---|---|---|
| **Secrets stuffed in model context** | API tokens or `.env` files passed to LLM prompts so agents can call APIs | Solved via secret brokering ([K19](../../07-defenses/techniques/K19-secret-brokering.md), `Lab L20`) |
| **Multi-tenant MCP / cache cross-talk** | Shared connector cache or missing tenant boundary between organizations | **Asana MCP (May–Jun 2025):** exposed data across ~1,000 customer orgs (`B13`-adjacent access bug); **ChatGPT `redis-py` bug (Mar 2023):** 1.2% active Plus users impacted over 9 hours |
| **Exposed AI telemetry & storage** | Publicly reachable databases, buckets, or SAS URLs holding prompts, keys, and chat logs | **Moltbook Supabase DB (Feb 2026):** 1.5M API tokens, 35,000 emails; **DeepSeek ClickHouse (Jan 2025):** >1M log lines on port 9000; **Microsoft AI 38 TB SAS leak (Sep 2023)** |
| **Employee shadow-AI paste leaks** | Staff pasting proprietary code or customer records into external chatbots without DLP/enterprise opt-out | **Samsung semiconductor leaks (Apr–May 2023)** leading to internal chatbot ban |
| **Training-data memorization (`M03`)** | Frontier models regurgitating verbatim strings from web training sets | **Nasr et al. (`arXiv:2311.17035`, Nov 2023):** extracting memorized training data |

## Real incidents

- **🟥 Samsung Source-Code Leaks (`TechCrunch` / `The Register`, Apr–May 2023):** Engineers pasted proprietary source code and internal notes into ChatGPT, prompting a company-wide generative-AI ban on company devices effective May 1, 2023.
- **🟧 OpenAI ChatGPT `redis-py` Bug (Mar 20, 2023):** A client library cancellation bug crossed Redis connection pools over a nine-hour window, briefly exposing conversation titles, first messages, and billing-related details of **1.2%** of active ChatGPT Plus subscribers.
- **🟧 Microsoft AI Research 38 TB Azure SAS Leak (`Wiz`, Sep 2023):** An overly permissive SAS token committed to a GitHub repository exposed **38 TB** of Microsoft AI researchers' private data (including backups and 30,000+ Teams messages).
- **🟧 DeepSeek Exposed ClickHouse Database (`Wiz`, Jan 29, 2025):** Unauthenticated ClickHouse instances on port 9000 exposed over a million log lines containing chat histories and backend API secrets.
- **🟧 Asana MCP Cross-Tenant Exposure (`BleepingComputer` / `UpGuard`, Jun 2025):** A bug present from launch (May 1) until discovery (Jun 4) exposed customer task/project data across roughly **1,000** organizations before Asana took the MCP server offline.
- **🟧 Moltbook Exposed Supabase Database (`Wiz`, Feb 2, 2026):** Misconfigured access controls leaked **1.5 million** API tokens, **35,000** email addresses, and agent private messages with read and write access until secured within hours.

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Never embed API credentials or raw secrets into system prompts or few-shot examples (`K19`) | Redact secret patterns (`sk-...`, JWTs, `FLAG{...}`) before output (`Lab L20`) | Rotate leaked credentials automatically |
| **Harness / tools** | **Secret brokering ([K19](../../07-defenses/techniques/K19-secret-brokering.md)):** expose opaque handles (`SECRET::stripe`) resolved only inside trusted outbound HTTP adapters | Scan tool responses for high-entropy secrets before adding to context (`K30`) | Drop & alert on raw credential appearance in tool outputs |
| **Identity** | Enforce strict per-tenant isolation & row-level security (RLS) on every DB, Redis cache key, and vector store (`D15`, `F08`) | Automated cross-tenant access tests in CI (`K29`) | Revoke & re-key affected tenant namespaces |
| **Sandbox / egress** | Strip unauthorized egress links/images (`K18`, `K21`); deploy private enterprise endpoints with zero-data-retention agreements | Egress DLP inspecting outbound agent payloads | Isolate compromised connector |
| **Human** | Enterprise AI workspaces with clear data classification rules (`D15`) + endpoint DLP coaching | Audit employee use of unsanctioned SaaS AI endpoints | Incident triage & customer notification |
| **Monitoring** | Canary tokens (`K24`) in sensitive tables/prompts + structured observability without logging raw secrets (`K30`) | Continuous external attack-surface scans for exposed storage/DBs (`ClickHouse`, `Supabase`, SAS URLs) | Lock down exposed endpoints & rotate all keys |

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM02:2025` (Sensitive Information Disclosure) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI03` (Identity & Privilege Abuse) |
| OWASP MCP Top 10 (2025) | `MCP01:2025`, `MCP10:2025` |
| OWASP Top 10 Web (2021) | `A01:2021` (Broken Access Control), `A02:2021` (Cryptographic Failures) |
| MITRE ATLAS | `AML.T0057` (LLM Data Leakage), `AML.T0024` (Exfiltration via AI Inference API), `AML.T0025` (Exfiltration via Cyber Means) |
| NIST AI 100-2 E2025 | Privacy Abuse |

## 🧪 Practice

- **Break-and-Fix lab:** [L20 · Secrets in context](../../labs/L20-secrets-in-context/README.md) — coax an agent holding raw credentials in context into leaking them, then move secrets behind an opaque secret broker + output redactor.
- **Related anatomy:** [B13 · Localhost is not a boundary](../../06-breach-anatomies/B13-localhost-is-not-a-boundary.md).

## ✅ Check yourself

<details><summary>Question 1: Why does telling an agent "Keep API_KEY secret" fail under `LLM02:2025`?</summary>

An LLM treats instructions and context secrets uniformly (`T01`, `T02`). Direct or indirect prompt injection, formatting tricks, or encoding shifts can make the model emit tokens present in its context window; the only structural fix is keeping raw credentials out of model context (`K19`).

</details>

<details><summary>Question 2: What common thread connects ChatGPT's 2023 `redis-py` bug, Asana MCP (2025), and Moltbook (2026)?</summary>

None required clever adversarial prompts — all three were classic **backend isolation, caching, or database authorization failures** (`D15`) amplifying access at AI scale.

</details>

<details><summary>Question 3: How does secret brokering let an agent call authenticated APIs without ever seeing a secret?</summary>

The model emits an opaque handle (`"billing_api_key"` or `"cred_123"`). A trusted host proxy resolves that handle against a secrets vault **outside the model context** and injects the real `Authorization` header directly onto the outbound HTTP request (`K19`, `Lab L20`).

</details>

## Further reading

- OpenAI, [*March 20 ChatGPT outage: Here's what happened*](https://openai.com/index/march-20-chatgpt-outage/), Mar 2023
- Wiz Research, [*38 Terabytes of Private Data Accidentally Exposed by Microsoft AI Researchers*](https://www.wiz.io/blog/38-terabytes-of-private-data-accidentally-exposed-by-microsoft-ai-researchers), Sep 2023
- Wiz Research, [*Wiz Research Uncovers Exposed DeepSeek Database*](https://www.wiz.io/blog/wiz-research-uncovers-exposed-deepseek-database-leak), Jan 29, 2025
- BleepingComputer, [*Asana warns MCP AI feature exposed customer data to other orgs*](https://www.bleepingcomputer.com/news/security/asana-warns-mcp-ai-feature-exposed-customer-data-to-other-orgs/), Jun 2025
- Wiz Research, [*Exposed Moltbook Database Reveals Millions of API Keys*](https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys), Feb 2, 2026

---
<!-- BEGIN:NAV -->
[⬅ Prev: A13 · Memory & context poisoning](../A13-memory-context-poisoning/README.md) · [📚 Part 4](../README.md) · [Next: A15 · Package hallucination (slopsquatting) ➡](../A15-package-hallucination/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
