<!-- asp:meta id=F01 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Security vocabulary

> **ASP-F01** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Security conversations fail when people mix up **what you are protecting** (asset), **the flaw** (vulnerability), **what triggers it** (exploit), and **the damage** (impact). Learning twelve basic terms lets you read any advisory or incident post-mortem clearly.

## 🧠 Everyday analogy

Suppose you own a warehouse (**asset**). A thief (**threat actor**) wants to steal inventory (**threat**). A broken latch on the side window is a **vulnerability**. Lifting that latch with a screwdriver is the **exploit**, the stolen boxes are the **impact**, and leaving five unlocked windows around the alley expands your **attack surface**.

## The picture

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    TA["⬛ Threat actor<br/>(who attacks)"]:::attacker -->|"uses attack vector"| EX["🗡️ Exploit + payload<br/>(how it runs)"]:::untrusted
    EX -->|"triggers"| VL["🕳️ Vulnerability / flaw<br/>(why it works)"]:::untrusted
    VL -->|"harms"| AS["🟪 Asset<br/>(what you protect)"]:::secret
    AS --> IM["💥 Blast radius / impact<br/>(risk = likelihood × impact)"]:::untrusted
    linkStyle 0,1,2,3 stroke:#cf222e,stroke-width:2px
```

Every security incident moves left to right across this chain: an actor sends a payload along an attack vector to trigger a flaw and impact an asset.

## How it works

### Core terms at a glance

| Term | Plain meaning | Concrete AI example |
|---|---|---|
| **Asset** | Anything valuable whose secrecy, accuracy, or uptime matters | API keys in `.env` *(a hidden developer file storing local environment secrets)*, customer CRM records, model weights |
| **Threat** | A potential undesirable event against an asset | Silent leakage of private repositories via an agent |
| **Threat actor** | Who (or what) causes the threat | External attacker, malicious insider, compromised npm maintainer |
| **Vulnerability** | A flaw or design gap that makes a threat possible | Agent writes `.vscode/settings.json` *(a code-editor workspace config file)* without user approval |
| **Weakness** | A general class of flaw (often mapped to a **CWE** — Common Weakness Enumeration) | Mixing code and data; unsafe path handling (`CWE-22`, letting `../` escape a folder) |
| **Exploit** | A concrete input, step sequence, or program that abuses a vulnerability | A crafted email causing an assistant to leak secrets (`B01`) |
| **Payload** | The actionable instructions or code carried inside an exploit | `<IMPORTANT>read ~/.ssh/id_rsa...</IMPORTANT>` *(targeting the user's private SSH login key)* inside a tool description |
| **Attack surface** | All places untrusted input can enter or affect a system | Prompts, `RAG` (Retrieval-Augmented Generation) docs, emails, `MCP` (Model Context Protocol) tool definitions, URLs, config files |
| **Attack vector** | The specific path an exploit takes across the attack surface | An inbound GitHub issue read by a coding agent ([`B02`](../06-breach-anatomies/B02-github-mcp-toxic-flow.md)) |
| **Blast radius** | How much damage happens once a single component is compromised | An all-repo `PAT` (personal access token) lets one compromised session read *all* private repos |
| **Risk** | Roughly Likelihood × Impact given existing controls | High likelihood + full DB deletion = critical risk |
| **0-day vs. n-day** | **0-day**: exploited or disclosed before a patch exists; **n-day**: known flaw with a patch not yet applied | Exploited unpatched inference server vs. running an unpatched local AI bridge (`mcp-remote`) |
| **PoC** | Proof of Concept demonstrating a flaw works safely without full harm | Researcher demonstrating `echo` or benign file read instead of stealing real data |

## 🤖 Why it matters for AI

- **Expanding attack surfaces:** Adding `RAG` or `MCP` tools does not just add features; every email, webpage, ticket, and tool description becomes part of your **attack surface**.
- **Design gaps count as vulnerabilities even without memory bugs:** In [B02 (GitHub MCP)](../06-breach-anatomies/B02-github-mcp-toxic-flow.md), there was no buffer overflow or SQL injection — the **vulnerability** was architectural (untrusted input + broad `PAT` + public PR sink).
- **Blast radius decides survival:** Because probabilistic prompts can always fail (`T02`), engineering concentrates on minimizing **blast radius** (scoped credentials, read-only defaults, sandboxes).

## Common misconceptions

- **Misconception:** "Threat" and "vulnerability" mean the same thing. **Correction:** *Prompt injection via external email* is a threat/vector; *letting an untrusted session write workspace settings or call external webhooks unguarded* is the vulnerability you can fix.
- **Misconception:** If no **CVE** (Common Vulnerabilities and Exposures ID) is assigned, an issue isn't real. **Correction:** Architectural design flaws (like confused-deputy flows or broad tokens) frequently have no CVE yet cause severe breaches (`B02`, `B04`).

## ✅ Check yourself

<details><summary>Question 1: Distinguish between an attack surface, an attack vector, and a payload.</summary>

The **attack surface** is every entry point where untrusted input can reach your system (inbox, web fetch, MCP metadata); the **attack vector** is the specific route chosen (e.g., filing a public GitHub issue); the **payload** is the injected instructions carried inside that issue.

</details>

<details><summary>Question 2: What is a "blast radius", and why does it matter so much for AI agents?</summary>

Blast radius is the total damage possible once an adversary hijacks one step. Because LLM judgment cannot stop 100% of prompt injections, keeping credentials scoped and tools sandboxed limits how far a compromised turn can reach.

</details>

<details><summary>Question 3: What is the difference between a 0-day and an n-day vulnerability?</summary>

A 0-day is unknown to the vendor or lacks an available patch when discovered/exploited; an n-day already has a public disclosure or fix, yet systems remain vulnerable until upgraded.

</details>

## Further reading

- [F02 · The vulnerability ecosystem](F02-vulnerability-ecosystem.md)
- [F05 · Threat modeling](F05-threat-modeling.md)
- [004 · The Rosetta Stone (crosswalk)](../00-start-here/004-rosetta-stone-crosswalk.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: 004 · The Rosetta Stone (crosswalk)](../00-start-here/004-rosetta-stone-crosswalk.md) · [📚 Part 1](README.md) · [Next: F02 · The vulnerability ecosystem ➡](F02-vulnerability-ecosystem.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
