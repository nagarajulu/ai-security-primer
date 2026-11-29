<!-- asp:meta id=T06 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# The AI attack-surface atlas

> **ASP-T06** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Before reading 29 attack classes in Parts 4–5, hold the entire attack surface on one page using an **eight-plane teaching map**: **(1) Context & Prompts**, **(2) Protocol & Tool Metadata**, **(3) Composition & Multi-Agent**, **(4) Tool Implementation & Code Execution**, **(5) RAG & Memory**, **(6) Identity & Delegation**, **(7) Infrastructure, Endpoints & Supply Chain**, and **(8) Human & Real-World Actuation**. Every OWASP ID, MITRE ATLAS technique, and defense layer sits on one of these eight planes.

## 🧠 Everyday analogy

When emergency responders arrive at an airport, they don't memorize a flat list of 500 individual hazards; they slice the airport into **zones** (perimeter fence, baggage screening, fuel farm, air traffic control, cockpit, passenger cabin). Splitting an AI architecture into **eight concrete planes** makes threat modeling during design reviews (`ASP-S00`) fast and exhaustive.

## The picture

```mermaid
flowchart TB
    classDef atk fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    P1["1 · Context & Prompts<br/>Direct · indirect · hidden Unicode"]:::atk --> Core["🧠 Model & Harness"]:::neutral
    P2["2 · Protocol & Metadata<br/>Tool poisoning · rug pulls · sampling"]:::atk --> Core
    P3["3 · Multi-Agent Composition<br/>Agent cards · cascades"]:::atk --> Core
    P5["5 · RAG & Memory<br/>Poisoned corpora · state persistence"]:::atk --> Core
    Core --> P4["4 · Tool Execution<br/>SSRF · CWE-22 · SQLi · config tampering"]:::atk
    Core --> P6["6 · Identity & Credentials<br/>Static keys · OAuth confused deputy"]:::secret
    Core --> P7["7 · Infra & Supply Chain<br/>Localhost · pickle · slopsquatting · ML evasion"]:::control
    Core --> P8["8 · Human & Actuation<br/>Markdown exfil · SOP bypass · loops · UI deception"]:::atk
```

Every AI attack enters through one of the upper/left **input & state planes** (`1–3`, `5`), rides through the reasoning core, and strikes an **execution, identity, infrastructure, or actuation plane** (`4`, `6–8`) unless stopped outside the model.

## How it works

### The 8-Plane Teaching Map (Crosswalked to Part 4–5, Frameworks & Part 7)

| Plane | What lives here | Attack classes (`Parts 4–5`) | OWASP (`LLM / ASI / MCP`) | MITRE ATLAS & NIST 100-2 | Flagship breaches & primary defenses |
|---|---|---|---|---|---|
| **1 · Context & Prompts** | System instructions, user inputs, hidden Unicode/ANSI/visual channels | `A01`, `A02`, `A03`, `A04`, `A14` | `LLM01:2025`, `LLM02:2025`, `LLM07:2025`, `ASI01`, `MCP06` | `AML.T0051`, `AML.T0054`, `AML.T0056`, `AML.T0068`; NIST Abuse & Privacy | `B01`, `B02` · `K01`–`K08`, `K11`–`K12`, `K22` |
| **2 · Protocol & Tool Metadata** | MCP `tools/list`, schemas, `sampling/createMessage`, `elicitation`, dynamic server changes | `A08` | `LLM01:2025`, `LLM03:2025`, `ASI04`, `MCP03:2025`, `MCP04:2025` | `AML.T0110`, `AML.T0109`, `AML.T0115.002`; NIST Poisoning / Supply Chain | `B03` · `K16`, `D07`, `L05`, `L06` |
| **3 · Multi-Agent Composition** | Orchestrator–worker handoffs, A2A Agent Cards, delegation loops | `A18` | `LLM06:2025`, `ASI07`, `ASI08`, `MCP10:2025` | `AML.T0084.003`, `AML.T0099`; NIST Abuse & Misuse | `B18` · `D11`, `K09`–`K10`, `K13`, `L12` |
| **4 · Tool Implementation & Code Exec** | Local tool handlers, shell/git/SQL wrappers, agent settings & hooks | `A06`, `A07`, `A09`, `A10` | `LLM05:2025`, `LLM06:2025`, `ASI02`, `ASI05`, `MCP02`, `MCP05` | `AML.T0049`, `AML.T0050`, `AML.T0053`, `AML.T0081`; NIST Software Flaws | `B05`, `B10`, `B16`, `B17` · `D05`, `K09`, `K14`, `K15`, `K17`, `L07`–`L09`, `L13` |
| **5 · Retrieval, RAG & Memory** | Vector DBs, chunking/ACLs, compacted history, persistent user memory | `A12`, `A13` | `LLM04:2025`, `LLM08:2025`, `ASI06`, `MCP10:2025` | `AML.T0070`, `AML.T0071`, `AML.T0080`; NIST Data Poisoning | `B01`, `SpAIware` · `D08`, `K13`, `L10`, `L11` |
| **6 · Identity, Creds & Delegation** | API keys, `.env` files, OAuth 2.1 tokens, `RFC 8707` audience, sub-agent scopes | `A11` | `LLM06:2025`, `ASI03`, `MCP01:2025`, `MCP07:2025` | `AML.T0083`, `AML.T0098`, `AML.T0091.000`; NIST Abuse & Misuse | `B04`, `B07` · `D10`, `K19`, `K20`, `L20` |
| **7 · Infra, Endpoints & Supply Chain** | Model weights (`pickle`), PyPI/npm/skills, `localhost` ports, inference APIs | `A15`, `A16`, `A17`, `M01`–`M06` | `LLM03:2025`, `LLM04:2025`, `ASI04`, `ASI05`, `MCP04`, `MCP09` | `AML.T0010`, `AML.T0049`, `AML.T0060`, `AML.T0078`, `AML.T0115`; NIST Evasion/Poison/Privacy | `B06`, `B12`, `B13` · `D14`, `K25`–`K29`, `L15`, `L16`, `L23`, `L24` |
| **8 · Human & Real-World Actuation** | Chat UI image/link rendering, agentic browsers, approval fatigue, budgets | `A05`, `A19`, `A20`, `A21`, `A22` | `LLM09:2025`, `LLM10:2025`, `ASI01`, `ASI08`, `ASI09`, `ASI10` | `AML.T0034`, `AML.T0048`, `AML.T0077`, `AML.T0100`, `AML.T0108`; NIST Availability/Misuse | `B08`, `B09`, `B11`, `B15` · `D06`, `K18`, `K21`, `K23`, `K29`–`K30`, `L22` |

### Adversary-operated threat-landscape overlay (outside defender system planes)

Planes `1–8` describe **defender-owned surfaces** where architecture controls apply. Track **adversary-operated offensive AI (`A23`)** as an external threat-landscape overlay across Planes `4`, `6`, and `7` (machine-speed CVE scanning, credential reuse, and LotL local CLI abuse):

| Overlay | Adversary behavior | Classes | Primary framework & mitigations |
|---|---|---|---|
| **Adversary-Operated AI (`A23`)** | Attacker-orchestrated recon/exploitation (`GTG-1002`), local AI CLI LotL (`Nx s1ngularity`), phishing-resistant bypasses | `A23` (`B06`, `B14`) | MITRE ATT&CK (`T1195`), `AML.T0102`, `AML.T0103`, `AML.T0112.000` · FIDO2/MFA, host secret isolation (`K19`), EDR + SOC telemetry (`D13`, `K24`, `K30`) |

### Frontier runtime surface shifts (2025–2026)

Three runtime shifts widen every surface above beyond single-turn chat:

- **Long-horizon async and background agents**: Agents running unattended over hours or days widen the compromise window; poisoned memory (`S10`), stale approvals, or credential drift can trigger delayed execution far from the original user session ([D10](../07-defenses/patterns/D10-agent-identity.md)).
- **Reasoning / thinking-token leakage and compute budgets**: Extended chain-of-thought traces exposed to users or logs can leak hidden system prompts, PII, or tool secrets, while unbounded reasoning loops create latency and token-spend DoS ([A21](../04-attack-classes/A21-unbounded-consumption/README.md), [K23](../07-defenses/techniques/K23-budgets-loop-breakers.md)).
- **GUI / computer-use policy collapse**: Vision-language agents acting directly on arbitrary desktop or browser pixels cannot rely on typed JSON tool schemas alone; adversarial UI overlays, deceptive modals, and OS-level focus hijacking bypass API-level argument validators ([K15](../07-defenses/techniques/K15-argument-guards.md), [S06](../08-system-design/S06-browser-agent.md)).

### How to use this atlas during an architecture review (`ASP-S00`)

1. Draw your system's Data-Flow Diagram (`P11`).
2. Walk top-to-bottom across **all eight planes**: check whether any plane touches untrusted inputs while sharing credentials or sinks with another (`T04`).
3. Look up exact framework IDs and deeper reading via [004 · The Rosetta Stone (crosswalk)](../00-start-here/004-rosetta-stone-crosswalk.md).

## 🔁 Classic analog · OSI Layers / STRIDE per trust boundary

Just as network engineers avoid overlooking transport or physical flaws by stepping through protocol layers, walking these eight AI planes keeps teams from spending 100% of their effort on Plane 1 (prompt wording) while leaving Plane 2 (MCP tool descriptions), Plane 4 (file/SSRF bugs), or Plane 7 (unauthenticated local ports) wide open.

## Common misconceptions

- **Misconception:** "Securing Plane 1 (prompt injection filters) protects all eight planes." **Correction:** Even with zero prompt injection, Plane 4 suffers SSRF/path traversal (`B16`, `B17`), Plane 6 fails via cross-tenant bugs (`Asana MCP`) or over-scoped keys (`B04`), and Plane 7 falls to backdoored skills/weights (`B06`, `B12`).
- **Misconception:** "OWASP LLM Top 10 alone covers every agent plane." **Correction:** Plane 2 (MCP), Plane 3 (Inter-Agent), and Plane 8 (Rogue Agents / Human Trust) require combining `OWASP LLM 2025`, `OWASP Agentic (2026)`, `OWASP MCP 2025`, and `MITRE ATLAS` (`004`).

## ✅ Check yourself

<details><summary>Question 1: Why does this atlas separate *Protocol & Metadata* (Plane 2) from *Tool Implementation Bugs* (Plane 4)?</summary>

In Plane 2 (`A08`), the MCP tool code might have zero CWEs, yet malicious text inside `tools/list` descriptions hijacks the LLM's choices (`B03`). In Plane 4 (`A09`), the LLM might obey, yet an MCP handler has path traversal or SSRF (`B16`, `B17`). They need distinct defenses (`K16` pinning vs `K15` argument/path guards).

</details>

<details><summary>Question 2: Which two planes turn read-only chatbots without bash access into real breach risks?</summary>

**Plane 5 (RAG & Memory)** — poisoned corpora / cross-ACL chunks leaking confidential facts (`B01`, `A12`) — and **Plane 8 (Human & Real-World Actuation)** — Markdown image/link exfil or misleading statements (`B11`, `B15`).

</details>

<details><summary>Question 3: Where should you jump after identifying which plane applies to your product's highest risk?</summary>

Jump straight to the mapped **Part 4 (`A01`–`A23`)** or **Part 5 (`M01`–`M06`)** attack page for variants & incident precedents, and its linked **Part 7 (`D`/`K`)** controls (including `K06`–`K09`, `K11`–`K12`, `K29`) and **Break-and-Fix lab (`L00`–`L24`)**.

</details>

## Further reading

- [004 · The Rosetta Stone (crosswalk)](../00-start-here/004-rosetta-stone-crosswalk.md)
- [Part 4 · LLM & Agent Attack Classes](../04-attack-classes/README.md) · [Part 5 · Classic ML Attacks](../05-classic-ml-attacks/README.md)
- [D01 · The defense-in-depth stack for AI systems](../07-defenses/patterns/D01-defense-in-depth-stack.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: T05 · Excessive agency & blast radius](T05-excessive-agency-blast-radius.md) · [📚 Part 3](README.md) · [Next: A01 · Direct prompt injection & jailbreaks ➡](../04-attack-classes/A01-direct-prompt-injection/README.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
