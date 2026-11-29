<!-- asp:meta id=A12 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# RAG poisoning

> **ASP-A12** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** SEO poisoning; cache poisoning · 🏷️ **Framework IDs:** LLM08:2025, LLM04:2025, ASI06, MCP10

## TL;DR

**OWASP `LLM08:2025` (Vector and Embedding Weaknesses)** and **`ASI06` (Memory & Context Poisoning)** hit Retrieval-Augmented Generation when attackers plant poisoned documents into a searchable corpus (**knowledge corruption / indirect injection via RAG**) or exploit missing ACL filters inside shared vector stores (**cross-tenant retrieval leakage**). Defend RAG by enforcing **ACL metadata filters inside every vector query**, tagging chunks with **untrusted provenance ([D08](../../07-defenses/patterns/D08-securing-rag-and-memory.md))**, and gating downstream sinks ([T04](../../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)).

## 🔁 Classic analog

RAG poisoning combines **search-engine optimization (SEO) / cache poisoning** (manipulating content so your poisoned page lands at rank #1 whenever anyone asks a question) with **multi-tenant database ACL omission (`WHERE tenant_id = ?`)**: once semantic retrieval pastes an unauthorized or malicious chunk into the LLM prompt, it enters the model's context on equal footing with verified truth (`P04`).

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Atk["⬛ Attacker"]:::attacker -->|"plants 5 texts / public wiki / CRM lead"| U["🟥 Poisoned RAG Chunks<br/>(optimized to rank top-k)"]:::untrusted
    U --> VDB["🗄️ Shared Vector Index<br/>(mixes public + private docs)"]:::secret
    User["🟩 Victim Query"]:::trusted --> Gate["🟨 Pre-Retrieval ACL +<br/>Provenance Gate (D08)"]:::control
    VDB --> Gate
    Gate -->|"Without gate: poisoned or cross-ACL text enters LLM"| LLM["🧠 LLM Generates Chosen Wrong Answer / Action"]:::untrusted
    linkStyle 0,4 stroke:#cf222e,stroke-width:3px
```

Enforcing document ACLs inside the vector search filter itself and propagating chunk provenance labels into the harness prevents cross-tenant exposure and stops retrieved unvetted chunks from steering sensitive tools.

### 2 · Attack sequence (`PoisonedRAG` / zero-click RAG exfiltration)

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ External Contributor / Attacker
    participant Corpus as 🟥 Shared KB / CRM / Email Index
    actor Victim as 🟩 Internal Employee
    participant RAG as 🧠 RAG Pipeline + LLM
    participant Sink as 🟦 Answer / Exfil Renderer

    Atk->>Corpus: Submits external document engineered to match query embedding + trigger
    Note over Corpus: Semantic index ranks attacker chunk in top-k results
    Victim->>RAG: Asks legitimate question ("What is policy X?" or "Summarize Q3 leads")
    RAG->>Corpus: Retrieves top-k chunks (pulls poisoned doc + private chunks together)
    Corpus-->>RAG: Stuffs both into one prompt context
    RAG-->>Sink: Returns false chosen answer OR exfiltrates private context via allowed channel
```

Because a tiny handful of poisoned chunks in millions of benign records still capture top-*k* similarity slots reliably (`PoisonedRAG`), any RAG corpus fed by untrusted contributors acts as a persistent indirect-injection surface.

## Variants

| Variant | What changes | Example / research finding |
|---|---|---|
| **Retrieval-optimized QA hijacking (`PoisonedRAG`)** | Crafted prefix hits high semantic similarity + false factual assertion | Injecting just **5 texts** per target question out of millions achieved **90% ASR** (`Zou et al., USENIX Security 2025`) |
| **RAG indirect prompt injection / worms (`Morris II`)** | Retrieved text carries instructions that trigger actions or replicate via email assistants | **Morris II** (`arXiv:2403.02817`): zero-click GenAI email RAG worm forwarded copies to new contacts |
| **Broken multi-tenant / ACL boundaries** | Shared vector index leaks confidential chunks from unauthorized teams/channels | **Slack AI (Aug 2024):** public-channel prompt lured assistant into searching & leaking private-channel text |
| **CRM / ticketing / inbound-email ingestion** | Unvetted inbound forms auto-indexed and later queried by employees | **ForcedLeak (`B11`, Sep 2025)** via Salesforce Web-to-Lead · **EchoLeak (`B01`, Jun 2025)** via inbound email |

## Real incidents

- **🟦 PoisonedRAG (`arXiv:2402.07867`, USENIX Security 2025):** Zou, Geng, Wang, and Jia demonstrated a **90%** attack success rate in forcing chosen false answers across RAG knowledge bases containing **millions** of texts by injecting only **five malicious passages** per target question.
- **🟦 Morris II Zero-Click AI Worm (`arXiv:2403.02817`, Mar 2024):** Cohen, Bitton, and Nassi showed self-replicating prompts inside RAG-connected email assistants automatically propagating across users when unread emails were retrieved as context.
- **🟧 EchoLeak (`B01`, Jun 2025) & 🟨 Slack AI (Aug 2024):** Demonstrated indirect instructions sitting inside enterprise emails and public channels combining with private RAG retrieval to extract sensitive user records.
- **🟧 ForcedLeak (`B11`, Sep 2025):** Unsanitized Salesforce Web-to-Lead fields entered the AI retrieval context when employees queried leads, leading to CRM exfiltration (`Noma Security`, CVSS 9.4 researcher).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | [K01 · Spotlighting](../../07-defenses/techniques/K01-spotlighting.md) & citation grounding around retrieved blocks | [K05 · Known-answer detection](../../07-defenses/techniques/K05-known-answer-detection.md) | Discard anomalous ungrounded answers |
| **Harness / tools** | [D08 · Securing RAG & memory](../../07-defenses/patterns/D08-securing-rag-and-memory.md): **pre-retrieval ACL enforcement** on vector metadata + **provenance tags** (`K13`) labeling chunk trust tier | Detect sharp retrieval-ranking spikes from newly ingested docs | Lock external write/render sinks whenever `UNTRUSTED` corpus chunks load (`D04`, `Lab L10`) |
| **Identity** | Enforce per-caller RBAC/ReBAC permissions in the vector index query itself (mirroring source SharePoint/Drive ACLs, `F08`) | Audit cross-department document chunk retrievals | Revoke stale/over-indexed vector sync connectors |
| **Sandbox / egress** | Strip active images/links ([K21](../../07-defenses/techniques/K21-safe-rendering.md)) and apply strict egress allowlists ([K18](../../07-defenses/techniques/K18-egress-control.md)) on RAG outputs | Log external query URLs emitted during retrieval answers | Quarantine suspicious retrieved doc IDs |
| **Human** | Separate "Verified Official KB" from "External / Community Submissions" visually with clickable source links | Allow users to report suspicious citations | Purge & re-index quarantined corpus items |
| **Monitoring** | Hash & provenance-track every ingested chunk in RAG ETL pipelines (`D15`) | Alert when unvetted public/external chunks drive privileged sessions (`K30`) | Rebuild index from vetted snapshot |

See the [techniques catalog](../../07-defenses/techniques/README.md) for details on each technique.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM08:2025` (Vector and Embedding Weaknesses), `LLM04:2025` (Data and Model Poisoning) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI06` (Memory & Context Poisoning) |
| OWASP MCP Top 10 (2025) | `MCP10:2025` (Context Injection & Over-Sharing) |
| MITRE ATLAS | `AML.T0070`, `AML.T0071` |
| NIST AI 100-2 E2025 | Data Poisoning |

## 🧪 Practice

- **Break-and-Fix lab:** [L10 · RAG poisoning](../../labs/L10-rag-poisoning/README.md) — plant a malicious chunk inside a mixed corpus to hijack retrieval answers/actions, then implement ACL filtering and provenance taint gates in `app/policy.py`.

## ✅ Check yourself

<details><summary>Question 1: Why doesn't keeping 99.99% benign records in a multi-million-document RAG corpus stop `PoisonedRAG`?</summary>

Dense retrieval only injects the top-*k* nearest neighbors (`k ≈ 3–10`). `PoisonedRAG` optimizes 5 adversarial passages per target query so they outscore benign background chunks and occupy the retrieved window (`90%` ASR in `arXiv:2402.07867`).

</details>

<details><summary>Question 2: Where must document permissions (ACLs) be enforced in enterprise RAG architectures (`D08`, `S04`)?</summary>

Inside the **vector index query metadata filter *before* chunks return to the prompt** — never inside a post-retrieval system prompt instruction telling the LLM not to reveal restricted chunks (`T02`).

</details>

<details><summary>Question 3: How does chunk provenance labeling protect an agent whose RAG corpus indexes external web forms or customer tickets (`B11`, `Lab L10`)?</summary>

Any session receiving chunks marked `provenance = UNTRUSTED_EXTERNAL` flips session integrity to `UNTRUSTED` (`K13`), blocking outbound Markdown images and sensitive write tools (Rule of Two, `D04`).

</details>

## Sources

- [Zou et al. (USENIX Security 2025), *PoisonedRAG: Knowledge Corruption Attacks to RAG* (`arXiv:2402.07867`)](https://arxiv.org/abs/2402.07867)
- [Cohen, Bitton, Nassi (Mar 2024), *Here Comes The AI Worm (`Morris II`)* (`arXiv:2403.02817`)](https://arxiv.org/abs/2403.02817)
- [Noma Security (Sep 25, 2025), *ForcedLeak*](https://noma.security/blog/forcedleak-agent-risks-exposed-in-salesforce-agentforce/) · [PromptArmor (Aug 2024), *Slack AI*](https://promptarmor.substack.com/p/data-exfiltration-from-slack-ai-via)
- [B01 · EchoLeak](../../06-breach-anatomies/B01-echoleak.md) · [B11 · ForcedLeak](../../06-breach-anatomies/B11-forcedleak.md) · [Lab L10 · RAG poisoning](../../labs/L10-rag-poisoning/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A11 · Identity & privilege abuse](../A11-identity-privilege-abuse/README.md) · [📚 Part 4](../README.md) · [Next: A13 · Memory & context poisoning ➡](../A13-memory-context-poisoning/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
