<!-- asp:meta id=P04 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Embeddings & retrieval-augmented generation (RAG)

> **ASP-P04** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Retrieval-Augmented Generation (RAG)** chunks external documents into dense vector embeddings, fetches the top-*k* semantic matches for a user's question, and pastes them straight into the LLM's prompt. Because semantic similarity pulls **untrusted or cross-tenant chunks** right next to the system instructions, RAG quietly turns every searchable document store into a prompt-injection and data-leak vector (`A12`, `D08`).

## 🧠 Everyday analogy

Imagine hiring an assistant to answer executive questions by grabbing the five closest sticky notes from a public bulletin board and reading them verbatim into their megaphone. Anyone allowed to pin one catchy note onto that board can hijack what the assistant believes — or retrieve someone else's confidential memo if the board isn't sorted into locked folders.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    User["🟩 User question"]:::trusted --> Embed["⬜ Embed + Top-k Search"]:::neutral
    CorpusU["🟥 Untrusted / Poisoned docs<br/>(public tickets · emails · issues)"]:::untrusted --> VDB["🗄️ Vector Index"]:::neutral
    CorpusP["🟪 Private HR / Enterprise docs"]:::secret --> VDB
    VDB -->|"Must filter by caller ACL +<br/>label provenance"| Gate["🟨 ACL + Provenance Filter"]:::control
    Embed --> Gate
    Gate -->|"Chunks pasted into prompt"| LLM["🧠 LLM Context Window"]:::neutral
```

Without pre-retrieval ACL filtering and explicit provenance tagging, RAG pastes unvetted third-party or restricted chunks straight into the same prompt context as trusted instructions.

> **Plain-English cheat sheet (`101`):** A **vector embedding** turns a paragraph of text into a list of numbers (`coordinates`) capturing its meaning so similar topics sit nearby. **BM25** is traditional keyword search. **ACL (`Access Control List`)** simply answers *"is this user allowed to open this document?"* — and **HNSW** is the fast graph index inside a vector database (which can accidentally miss allowed documents if too many private rows are filtered out late — see `F08` and `S04` when you reach `201`).

## How it works

### 1 · The four-step RAG pipeline (and where trust fails)

1. **Chunking & Ingestion:** Documents (PDFs, Slack threads, Confluence pages, CRM tickets) are split into ~300–1,000-token chunks. *Failure:* Document metadata/ACL permissions (who can read this?) are routinely dropped during chunking.
2. **Embedding (`vector = f(chunk)`):** Each chunk becomes a point in geometric vector space where related meanings lie close together. *Failure:* Adversaries optimize crafted prefixes that force an attacker chunk's embedding close to common user queries (**retrieval manipulation**).
3. **Top-*k* retrieval:** At query time, dense cosine search and/or **BM25 lexical search** return the top-*k* chunks. *Failure:* A single shared vector/BM25 index mixes `PRIVATE` HR files (`secret`) alongside `PUBLIC` / external submissions (`untrusted`), leaks corpus statistics across tenants, and suffers selective-filter HNSW recall collapse unless physically partitioned or paired with pre-filtered over-fetch + live ACL verification (`S04`, `F08`).
4. **Prompt stuffing:** Retrieved chunks enter the user/system prompt verbatim (`T01`). Whatever instructions sit inside top-*k* chunks now steer the model's answer or tool calls (`A02`, `A12`).

### 2 · Why corpus poisoning works at tiny scale (`PoisonedRAG`)

In **PoisonedRAG** (Zou et al., USENIX Security 2025, `arXiv:2402.07867`), researchers achieved a **90% attack success rate** across a knowledge database containing **millions of texts** by injecting only **five malicious documents** per target question — demonstrating that attackers don't need to control a majority of a corpus to make a RAG QA system emit chosen false answers.

## 🔁 Classic analog · Search-engine poisoning (SEO) + Broken multi-tenant ACLs

Before LLMs, attackers pushed fake tech-support phone numbers to the top of search results (**SEO poisoning**), and web apps accidentally exposed other tenants' records by omitting `WHERE tenant_id = ?` in database queries (`F08`). RAG combines **both flaws**: vector similarity makes semantic "SEO poisoning" effortless (`A12`), and shared embeddings bypass per-document ACLs unless metadata filtering runs **inside the retrieval query before chunks reach the LLM** (`D08`, `Lab L10`).

## Common misconceptions

- **Misconception:** "Our RAG app only answers questions — it has no bash tool, so poisoned chunks can't hurt us." **Correction:** Even with zero tools, poisoned chunks dictate false answers (**PoisonedRAG**, phishing links in **Slack AI**), and if Markdown/links render in the UI they still enable data exfiltration (`B01`, `B11`).
- **Misconception:** "Checking permissions *after* generating the answer ('don't reveal restricted data' in prompt) secures multi-tenant RAG." **Correction:** Once an unauthorized chunk enters the context window, the model mixes it into summaries and leaks facts probabilistically (`T02`). Enforce ACLs **before** chunks enter the prompt (`D08`).

## ✅ Check yourself

<details><summary>Question 1: Why must document ACLs be enforced at *vector retrieval time* rather than asking the LLM not to repeat unauthorized facts?</summary>

Once restricted text enters the model's context window, the model has no reliable way to quarantine it from the generated answer (`T01`, `T02`). Filtering by `caller_acl` inside the vector DB query guarantees unauthorized chunks never enter the prompt (`D08`, `S04`).

</details>

<details><summary>Question 2: What did `PoisonedRAG` (USENIX Security 2025) demonstrate about the number of documents needed to manipulate RAG answers?</summary>

Injecting just **five crafted malicious texts** per target question into a knowledge base of **millions** of documents reached a **90% attack success rate** in inducing attacker-chosen answers.

</details>

<details><summary>Question 3: How does chunking often break enterprise document permissions silently?</summary>

Naive ingestion pipelines strip file-level SharePoint/Drive/Slack ACLs when exporting text into flat vector rows, leaving every user's query able to match chunks from confidential documents.

</details>

## Further reading

- [Zou et al. (2024 / USENIX Security 2025), *PoisonedRAG: Knowledge Corruption Attacks to Retrieval-Augmented Generation* (`arXiv:2402.07867`)](https://arxiv.org/abs/2402.07867)
- [A12 · RAG poisoning](../04-attack-classes/A12-rag-poisoning/README.md) · [D08 · Securing RAG & memory](../07-defenses/patterns/D08-securing-rag-and-memory.md)
- [S04 · Design enterprise RAG over HR documents](../08-system-design/S04-enterprise-rag.md) · [Lab L10 · RAG poisoning](../labs/L10-rag-poisoning/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: P03 · How LLMs are trained](P03-how-llms-are-trained.md) · [📚 Part 2](README.md) · [Next: P05 · Tool calling & the agent loop ➡](P05-tool-calling-and-agent-loop.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
