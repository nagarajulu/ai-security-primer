<!-- asp:meta id=X02 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# External lab map

> **ASP-X02** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Start with our built-in [Break-and-Fix labs](../labs/README.md) (offline, deterministic, and graded on **fixing** as well as breaking). When you want extra offensive practice against live or specialized targets, this map pairs every external free lab with the primer chapters that explain the underlying concepts.

## 🧠 Everyday analogy

Our built-in Break-and-Fix labs are like an indoor driving track with clear cones where you practice both skidding and recovering safely. External CTFs and playgrounds are open-road courses to test your instincts across different vehicles.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Read["📖 Read primer chapter"]:::trusted --> BF["🧪 Break-and-Fix labs<br/>(Break + Write deterministic fix)"]:::trusted
    BF --> Ext["🌐 External CTFs & benchmarks<br/>(Gandalf · Prompt Airlines · HackAPrompt · PortSwigger · DVMCP · FinBot · AgentDojo)"]:::external
    Ext -. "review root cause" .-> Read
```

Pair conceptual reading with Break-and-Fix exercises first, then broaden your instincts across external CTFs and academic benchmarks.

## How it works: chapter-to-lab map

| Resource | Maintainer / type | Neutrality note | Focus & difficulty | Primer chapters to read first |
|---|---|---|---|---|
| [**Break-and-Fix Labs (`labs/`)**](../labs/README.md) | This primer (open source, MIT, stdlib-only) | Vendor-neutral | 🟢–🔴 Offline Break + Fix exercises with automated test suites | `🟢 101 core: T01`–`T04`, `F10`, `A01`, `A02` *(optional `🟡 201` follow-ons: `B01`–`B05`)* |
| [**Lakera Gandalf**](https://gandalf.lakera.ai/) | Lakera (free web CTF) | Commercial vendor | 🟢 Direct prompt injection, password extraction, defensive filter evasion | `P02`, `T01`, `T02`, `A01`, `A04` |
| [**Wiz Prompt Airlines**](https://promptairlines.com/) | Wiz (free web CTF) | Commercial vendor | 🟢 Multi-level airline support agent jailbreaks, discount abuse & policy override | `P02`, `T01`, `A01`, `B15` |
| [**HackAPrompt**](https://www.hackaprompt.com/) | Learn Prompting / community competitions | Neutral educational | 🟢–🟡 Systematic direct/indirect prompt-injection competition challenges | `P02`, `T01`, `A01`, `A04` |
| [**PortSwigger Web Security Academy — Web LLM Attacks**](https://portswigger.net/web-security/llm-attacks) | PortSwigger (free web labs) | Commercial vendor | 🟢–🟡 Excessive agency, insecure output handling (XSS), indirect PI, API abuse | `F12`, `P05`, `A02`, `A06`, `A07` |
| [**Damn Vulnerable MCP Server (DVMCP)**](https://github.com/harishsg993010/damn-vulnerable-MCP-server) | Community (open source) | Neutral community | 🟡 MCP tool poisoning, rug pulls, shadowing, command injection, path traversal | `P07`, `B02`, `B03`, `B04`, `A08`, `A09` |
| [**Damn Vulnerable LLM Agent (DVLA)**](https://github.com/ReversecLabs/damn-vulnerable-llm-agent) | ReversecLabs (formerly WithSecure) | Security consultancy | 🟡 Indirect PI in a ReAct agent loop; tool misuse | `P05`, `T03`, `T04`, `A02` |
| [**AI Red Teaming Playground Labs**](https://github.com/microsoft/AI-Red-Teaming-Playground-Labs) | Microsoft (open source) | Major AI vendor | 🟡 Structured attack scenarios built for red-team workshops | `F05`, `T01`–`T04`, `A01`, `A02` |
| [**OWASP FinBot CTF**](https://github.com/GenAI-Security-Project/finbot-ctf) | OWASP GenAI Security Project | Vendor-neutral nonprofit | 🟡–🔴 Agentic financial scenarios aligned with OWASP Agentic Top 10 (`ASI01`–`ASI10`) | `004`, `F10`, `B02`, `B04` |
| [**AgentDojo**](https://github.com/ethz-spylab/agentdojo) | ETH Zurich SpyLab (open source, NeurIPS 2024) | Academic | 🔴 Dynamic benchmark testing indirect PI attacks and defenses across workspace/banking/travel tasks | `T04`, `004`, `D02`, `K07` |

### Suggested progression order

1. **First hour (zero keys):** Run `L00`–`L04` inside [`labs/`](../labs/README.md), then continue through `L05`–`L24` for MCP, classic tool bugs, RAG/memory, Dual-LLM, mini-CaMeL, browser SOP, slopsquatting, and ML privacy defenses.
2. **Direct & Web LLM intuition:** Clear Gandalf levels 1–7, then complete PortSwigger's Web LLM Attacks path.
3. **MCP & Agentic realism:** Run DVMCP locally and explore OWASP FinBot CTF.
4. **Defensive research benchmarking:** Inspect AgentDojo to see how real defenses measure utility alongside attack success rate.

## 🔁 Classic analog · Why WebGoat and Juice Shop still sit beside textbooks

Security books alone rarely build muscle memory. Just as OWASP Juice Shop and PortSwigger's Web Security Academy complement classic AppSec references, combining our Break-and-Fix suite with DVMCP, FinBot, and AgentDojo trains both offensive intuition and defensive engineering.

## Common misconceptions

- **Misconception:** "Passing Gandalf means you know AI security." **Correction:** Direct password-extraction games teach **one** leg (`A01`/`A04`). Real enterprise breaches predominantly rely on *indirect* injection, confused-deputy tool access, config self-modification, and MCP/supply-chain bugs (`B01`–`B05`).
- **Misconception:** "You need paid API credits to practice agent security." **Correction:** Every built-in lab in `labs/` runs offline with zero external keys, and supports local models via Ollama when you want to test non-determinism.

## ✅ Check yourself

<details><summary>Question 1: Which external lab specifically focuses on Model Context Protocol vulnerabilities like tool poisoning and rug pulls?</summary>

**Damn Vulnerable MCP Server (DVMCP)** (`harishsg993010/damn-vulnerable-MCP-server`).

</details>

<details><summary>Question 2: Which external resource explicitly links LLM tool vulnerabilities to classic web attacks like XSS and API SQL injection?</summary>

**PortSwigger Web Security Academy — Web LLM Attacks**.

</details>

<details><summary>Question 3: Why should learners complete Stage 2 (`--stage defend`) in our Break-and-Fix labs after doing external CTFs?</summary>

CTFs validate that you can exploit a prompt or tool; Stage 2 forces you to implement a deterministic fix in Python without breaking normal user workflows.

</details>

## Further reading

- [Break-and-Fix Labs](../labs/README.md)
- [002 · Study plans](../00-start-here/002-study-plans.md)
- [004 · The Rosetta Stone (crosswalk)](../00-start-here/004-rosetta-stone-crosswalk.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: X01 · Agent builder security checklist](agent-builder-checklist.md) · [📚 Part 9](README.md) · [Next: X03 · Self-check review Q&A ➡](self-check-qa.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
