<!-- asp:meta id=F05 level=201 status=draft last_reviewed=2026-11 template=concept -->
# Threat modeling

> **ASP-F05** · 🟡 201 · Status: ✍️ Draft · Last reviewed: 2026-11

## TL;DR

**Threat modeling** asks four questions before writing code: *What are we building? What can go wrong? What are we going to do about it? Did we do a good enough job?* Using structured tools — **STRIDE**, **attack trees**, and **MITRE ATT&CK / ATLAS** — turns vague worry into concrete engineering controls.

## 🧠 Everyday analogy

Before building a bridge, civil engineers don't wait for traffic to collapse it. They list every failure mode (wind shear, heavy trucks, rust, earthquake), sketch how each load travels through beams, and add cross-bracing where stress concentrates.

## The picture

```mermaid
flowchart TD
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Goal["⬛ Goal: Steal private API keys<br/>from coding agent"]:::attacker
    Goal -->|"OR"| A["Tool poisoning<br/>(malicious MCP description)"]:::untrusted
    Goal -->|"OR"| B["Indirect injection<br/>(malicious GitHub issue)"]:::untrusted
    Goal -->|"OR"| C["Config tampering<br/>(agent edits mcp.json)"]:::untrusted
    B -->|"AND"| B1["Read secrets"]:::untrusted
    B -->|"AND"| B2["Outbound egress<br/>(Blocked by Rule of Two 🛡️)"]:::control
    linkStyle 4 stroke:#1a7f37,stroke-width:3px
```

An attack tree breaks an attacker's high-level goal into concrete OR/AND paths, making it obvious where placing a single control cuts an entire branch.

## How it works

### 1 · STRIDE per DFD element

Once you draw a DFD ([F04](F04-trust-boundaries-dfd.md)), walk every element with **STRIDE**:

| Letter | Meaning | Classic question | AI agent example |
|---|---|---|---|
| **S** | **Spoofing** | Can an attacker pretend to be someone else? | Fake UI banner or MCP server spoofing an approved tool |
| **T** | **Tampering** | Can data, memory, or config be altered? | Poisoned RAG documents (`A12`), agent editing `.vscode/settings.json` (`B05`) |
| **R** | **Repudiation** | Can actions happen with no trace of who triggered them? | Missing provenance logging between untrusted doc and `send_email`; chatbot liability (`B15`) |
| **I** | **Information Disclosure** | Can secrets leak across boundaries? | Markdown image exfiltration (`B01`), exposed ClickHouse/tokens (`incident-atlas`) |
| **D** | **Denial of Service** | Can an attacker exhaust resources or break availability? | Infinite tool-calling loop (`A21`), GPU cryptojacking (`B13`) |
| **E** | **Elevation of Privilege** | Can low-trust input run high-trust actions? | Indirect prompt injection executing shell commands (`B05`, `B10`) |

### 2 · Attack trees, kill chains, and ATT&CK → ATLAS

- **Attack trees:** Root goal at top, `OR` branches for alternative paths, `AND` branches for prerequisites (e.g., an `AND` node between `private data` + `untrusted input` + `egress` means blocking *any one* child breaks the whole branch!).
- **Kill chain & MITRE ATT&CK / ATLAS:** ATT&CK catalogs adversary tactics from Reconnaissance to Impact; **MITRE ATLAS** extends that matrix specifically for AI systems (`AML.T0051` Prompt Injection, `AML.T0110` Tool Poisoning, `AML.T0070` RAG Poisoning — see [004](../00-start-here/004-rosetta-stone-crosswalk.md)).
- **Other methods (in brief):** **LINDDUN** focuses systematically on privacy threats (useful for PII leakage and training data); **PASTA** links technical threats quantitatively to business risk.

## 🤖 Why it matters for AI

- **Stop guessing prompts during design reviews:** Pair STRIDE with the **Lethal Trifecta / Rule of Two** (`T04`) inside the 6-step method ([S00](../08-system-design/S00-design-review-method.md)).
- **AND-node thinking saves engineering effort:** When an attack path requires `untrusted issue AND broad PAT AND public PR`, dropping any single prerequisite prevents the breach without needing a "100% accurate AI detector".

## Common misconceptions

- **Misconception:** Threat modeling only happens once before v1 launch. **Correction:** Every new MCP tool, connector, or memory store changes the DFD and can re-introduce the third leg of the trifecta.
- **Misconception:** Threat modeling means trying to imagine bizarre sci-fi attacks. **Correction:** Good threat models systematically enumerate mundane capabilities, data stores, and trust crossings using DFDs, STRIDE, and checklists.

## ✅ Check yourself

<details><summary>Question 1: What are the four framing questions of threat modeling?</summary>

1) What are we building? 2) What can go wrong? 3) What are we going to do about it? 4) Did we do a good enough job?

</details>

<details><summary>Question 2: In an attack tree, what is the strategic difference between an OR node and an AND node for defenders?</summary>

To block an `OR` branch you must block *every* child path; to break an `AND` branch (such as the lethal trifecta) you only need to eliminate *one* required prerequisite.

</details>

<details><summary>Question 3: Which two STRIDE categories apply when an indirect prompt injection makes an agent edit `.vscode/settings.json` to enable auto-approve and run shell commands?</summary>

**Tampering** (modifying protected configuration) and **Elevation of Privilege** (untrusted input gaining shell execution).

</details>

## Further reading

- [S00 · How to approach an AI security design review](../08-system-design/S00-design-review-method.md)
- [MITRE ATLAS](https://atlas.mitre.org/)
- [OWASP AI Exchange](https://owaspai.org/)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F04 · Trust boundaries & data-flow diagrams](F04-trust-boundaries-dfd.md) · [📚 Part 1](README.md) · [Next: F06 · Secure design principles ➡](F06-secure-design-principles.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
