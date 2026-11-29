<!-- asp:meta id=003 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# The whole field in one picture

> **ASP-003** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

AI security splits into two halves: securing **models as software artifacts** (weights — the learned numeric parameters of a trained model, training data, inference APIs) and securing **AI systems that read untrusted data and take actions** (`RAG` — Retrieval-Augmented Generation, tools, `MCP` — Model Context Protocol, coding agents). Almost every real incident happens because a classic security principle was broken across those boundaries.

## 🧠 Everyday analogy

A standalone LLM is like an analyst locked in a glass room who can only pass written notes back through a slot. An **AI agent** unlocks the door, hands the analyst your company badge, opens your email, and gives them a phone to call external APIs. The threat model jumps from "might say something wrong" to "might abuse every tool you handed it."

## The picture

### 1 · How every part of this primer fits together

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    F["🧱 Part 1 · Classic principles<br/>code/data separation · least privilege<br/>confused deputy · IFC · sandboxing"]:::trusted
    AI["🤖 Part 2 · AI mechanics<br/>context window · RAG · tool loop<br/>MCP · coding & browser agents"]:::neutral
    WHY["💥 Part 3 · Core failures<br/>code/data collapse · model ≠ boundary<br/>lethal trifecta · excessive agency"]:::untrusted
    BREACH["🔬 Parts 4–6 · Attacks & real incidents<br/>EchoLeak · GitHub/Supabase MCP<br/>Copilot/Cursor · Nx · Replit"]:::untrusted
    DEF["🛡️ Part 7 · Structural defenses<br/>rule of two · capability/IFC · pinning<br/>scoped OAuth · sandboxes · egress control"]:::control

    F --> WHY
    AI --> WHY
    WHY --> BREACH
    BREACH --> DEF
    F -. "informs" .-> DEF
```

Classic security principles and AI mechanics intersect at four core failures, which explain the documented incidents and point directly to structural defenses.

### 2 · Signature thesis: classic principles → real AI breaches

```mermaid
flowchart LR
    classDef p fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef i fill:#ffebe9,stroke:#cf222e,color:#82071e

    P1["Code / data separation<br/>(SQLi, 2600 Hz)"]:::p
    P2["Confused deputy<br/>(Hardy 1988)"]:::p
    P3["Least privilege"]:::p
    P4["Complete mediation"]:::p
    P5["Secure defaults"]:::p
    P6["Safe deserialization"]:::p
    P7["Self-protection of TCB"]:::p

    I1["EchoLeak"]:::i
    I2["GitHub MCP toxic flow"]:::i
    I3["Supabase MCP"]:::i
    I4["Gemini CLI bypass"]:::i
    I5["ShadowRay / MCP Inspector"]:::i
    I6["HF pickle / LangGrinch"]:::i
    I7["Perplexity Comet"]:::i
    I8["Copilot YOLO / CurXecute"]:::i

    P1 --> I1 & I2 & I7
    P2 --> I2 & I3 & I7
    P3 --> I3
    P4 --> I4
    P5 --> I5
    P6 --> I6
    P7 --> I8
```

When you trace real-world incidents back to their root cause, the exact same seven Saltzer–Schroeder and Secure-SDLC (Software Development Lifecycle) principles reappear across different vendors and protocols. *(New to these incident names? Don't worry — every one on the right is unpacked step by step in Part 6; for now, focus on the seven principles on the left.)*

> **Plain-English legend for the classic references above:** `SQLi` = SQL injection · `2600 Hz` = 1970s phone-phreaking where audio tones inside the voice line acted as control commands · `Hardy 1988` = the original "confused deputy" compiler bug where a privileged helper abused its own write permissions for an unprivileged caller · `TCB` (Trusted Computing Base) = the core security-enforcing code that must protect its own rules · `IFC` (Information-Flow Control, covered in [F17](../01-security-fundamentals/F17-information-flow-control.md)) = tracking where private or untrusted data is allowed to travel.

## How it works

### Two eras of "AI security"

1. **Classic adversarial ML (`Part 5`):** Treats the model itself as the primary target. Attackers craft adversarial images that fool classifiers (**evasion**), slip backdoors into training datasets (**poisoning**), extract training records (**privacy**), or steal weights through API queries (**model extraction**).
2. **LLM and agentic security (`Parts 2–4, 6–8`):** Treats the **composed system** (prompt + retrieval + tools + credentials + UI + host) as the target. Even with a perfectly trained model, an attacker can plant instructions inside ordinary data (emails, web pages, GitHub issues, tool descriptions) to hijack the agent's tools, read private data, edit workspace configs, or exfiltrate secrets.

### Why defenses cannot live inside the prompt alone

Because an LLM treats instructions and untrusted data as tokens in one shared context window ([T01](../03-why-ai-breaks-security/T01-code-data-collapse.md)), asking the model politely ("never leak secrets") or adding an LLM classifier fails against adaptive attackers ([T02](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md)). Durable security lives **outside the model**: deterministic policy gates, scoped credentials, isolated execution environments, and careful control over which combinations of capabilities exist in one session ([T04](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)).

## 🔁 Classic analog · 🤖 Why it matters for AI

In the 1990s and 2000s, web developers initially tried to block SQL injection and XSS with regex blacklists on input strings. Security stabilized only when engineers moved to structural separation (parameterized SQL queries, context-aware output encoding, Content Security Policy, Same-Origin isolation). Agentic AI is going through the exact same transition right now — moving from "better system prompts" to structural isolation, capability-scoped tools, and information-flow controls.

## Common misconceptions

- **Misconception:** "AI security" just means stopping a chatbot from saying offensive things. **Correction:** Content safety / alignment is one slice; for agents connected to files, code, databases, and networks, the bigger risks are remote code execution, credential theft, silent data exfiltration, and unauthorized actions.
- **Misconception:** A model with a 99% prompt-injection detection score is safe enough to guard production tools. **Correction:** Attackers get unlimited retries; deterministic enforcement at the tool and network boundary is what keeps 1% bypasses from becoming breaches.

## ✅ Check yourself

<details><summary>Question 1: Why did the threat landscape shift dramatically when LLMs gained tool calling and MCP servers?</summary>

A plain chatbot can only output text to the user. Once an LLM can invoke tools, read private repositories or databases, and send outbound requests, a prompt injection becomes a remote control over the user's permissions and systems.

</details>

<details><summary>Question 2: Give two classic security failures that recur inside modern AI breaches.</summary>

1) Mixing instructions and data in one channel (seen in prompt injection like EchoLeak), and 2) Over-privileged credentials / missing least privilege (seen in Supabase MCP `service_role` [admin database key] exposure and GitHub PAT [personal access token] toxic flows).

</details>

<details><summary>Question 3: Where must hard authorization decisions be enforced in an AI agent architecture?</summary>

Outside the LLM, in deterministic code (the harness, tool proxy, policy engine, identity provider, and OS sandbox) that inspects concrete tool calls, destinations, and session state before execution.

</details>

## Further reading

- [Part 1 · Security fundamentals](../01-security-fundamentals/README.md)
- [Part 3 · Why AI breaks security](../03-why-ai-breaks-security/README.md)
- [The Rosetta Stone (crosswalk)](004-rosetta-stone-crosswalk.md)
- [Incident Atlas](../06-breach-anatomies/incident-atlas.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: 002 · Study plans](002-study-plans.md) · [📚 Part 0](README.md) · [Next: 004 · The Rosetta Stone (crosswalk) ➡](004-rosetta-stone-crosswalk.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
