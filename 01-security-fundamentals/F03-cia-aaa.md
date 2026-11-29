<!-- asp:meta id=F03 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# CIA triad, AAA & friends

> **ASP-F03** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Security engineering protects three core properties — **Confidentiality**, **Integrity**, and **Availability** (the **CIA triad**) — enforced operationally through **AAA** (**Authentication**, **Authorization**, **Accounting**), plus **Non-repudiation** and **Privacy**. Every AI attack violates at least one vertex of this model.

## 🧠 Everyday analogy

For a hospital pharmacy: **Confidentiality** keeps patient prescriptions private; **Integrity** guarantees nobody swaps dosage numbers on a label; **Availability** ensures the system works during an emergency; **Authentication** checks the doctor's badge; **Authorization** checks whether a nurse can sign a narcotics order; and **Accounting** keeps the tamper-evident prescription log.

## The picture

```mermaid
flowchart TB
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    C["🟪 Confidentiality<br/>(Only authorized readers)<br/>AI breach: EchoLeak, training-data leak"]:::secret
    I["🟨 Integrity<br/>(Untampered data, models, actions)<br/>AI breach: Poisoned RAG, tool poisoning"]:::control
    A["🟦 Availability<br/>(Usable under abuse)<br/>AI breach: Denial-of-wallet loops"]:::external

    C --- I
    I --- A
    A --- C
```

Every AI risk maps onto one or more vertices of the CIA triad: keeping secrets secret (Confidentiality), keeping instructions and tools untampered (Integrity), and keeping compute and tools responsive (Availability).

## How it works

### The CIA triad in AI systems

| Property | Classic meaning | What breaks in AI |
|---|---|---|
| **Confidentiality** | Data is disclosed only to authorized parties | Indirect injection steals emails/files (`B01`, `B02`); exposed DBs (`incident-atlas`); training-data extraction (`M03`) |
| **Integrity** | Data, code, and decisions cannot be tampered with undetectably | Untrusted text steers tool calls (`T01`); RAG/memory poisoning (`A12`, `A13`); agent edits `.vscode/settings.json` (`B05`); poisoned weights (`M02`) |
| **Availability** | Systems stay usable and affordable under normal or hostile load | Runaway agent tool loops (`A21`); cryptomining on unauthenticated Ray clusters (`B13`) |

### AAA, Non-repudiation & Privacy

- **Authentication (`AuthN`):** *Who are you?* (Human user, service account, or sub-agent — [F07](F07-authentication.md)).
- **Authorization (`AuthZ`):** *What are you allowed to do?* (Read vs. delete, scoped repo vs. whole org — [F08](F08-authorization-models.md)).
- **Accounting (Audit):** *What happened, when, and triggered by whose input?* Crucial for forensics ([F20](F20-logging-detection-ir.md)).
- **Non-repudiation & Accountability:** Proving an actor or organization is responsible for an action or commitment — underscored in *Moffatt v. Air Canada* (`B15`), where the airline was held liable for its chatbot's statement.
- **Privacy vs. Security:** Security enforces access rules; **privacy** governs collecting, retaining, and minimizing personal data (e.g., whether prompts are stored or used to train models).

## 🤖 Why it matters for AI

- **Integrity failures cause Confidentiality failures:** Unlike simple encryption bugs, prompt injection is an **integrity failure** (untrusted input enters the control plane) that immediately triggers a **confidentiality failure** (the hijacked agent reads private files and sends them out).
- **Information Flow Control (`F17`) tracks both C and I explicitly:** Confidentiality says *who may read it*; Integrity says *who may influence it*. Both labels are essential for securing agents (`K08`).

## Common misconceptions

- **Misconception:** "We encrypt all traffic with TLS and encrypt our database at rest, so confidentiality is handled." **Correction:** TLS and disk encryption protect data in transit and on disk, not once an authorized agent decrypts it into an untrusted LLM context window (`B01`, `B04`).
- **Misconception:** "Authentication and authorization are the same check." **Correction:** An authenticated agent acting with a valid user's token still needs per-action **authorization** to ensure an untrusted web page isn't driving it (`T03`).

## ✅ Check yourself

<details><summary>Question 1: Which CIA property fails first when an attacker hides instructions inside a webpage that an agent summarizes?</summary>

**Integrity** fails first (untrusted external instructions corrupt the agent's control flow), which then commonly leads to a **Confidentiality** or **Availability** breach.

</details>

<details><summary>Question 2: Give an example of an AI Availability failure.</summary>

Tricking an agent into an infinite expensive tool loop (denial-of-wallet, `A21`), or hijacking unauthenticated inference/compute clusters for cryptomining (`B13`).

</details>

<details><summary>Question 3: How does *Accounting* help when investigating an agent incident?</summary>

An immutable audit trail linking each tool call back to the prompt, retrieved document, and user identity lets responders reconstruct how an indirect injection triggered an unauthorized action.

</details>

## Further reading

- [F17 · Information-flow control, made intuitive](F17-information-flow-control.md)
- [F07 · Authentication](F07-authentication.md) & [F08 · Authorization models](F08-authorization-models.md)
- [A14 · Sensitive information disclosure](../04-attack-classes/A14-sensitive-information-disclosure/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F02 · The vulnerability ecosystem](F02-vulnerability-ecosystem.md) · [📚 Part 1](README.md) · [Next: F04 · Trust boundaries & data-flow diagrams ➡](F04-trust-boundaries-dfd.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
