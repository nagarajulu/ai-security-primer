<!-- asp:meta id=X05 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Reading canon

> **ASP-X05** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Every reliable field is built on a small shelf of primary papers, classic security landmarks, and empirical incident write-ups.** This curated reading canon organizes verified foundational classics, must-read AI security papers, deep-dive architectural defenses, and authoritative field advisories into three study tiers — avoiding noise, hype, and unverified claims.

## 🧠 Everyday analogy

Instead of scrolling through a thousand disconnected blog summaries on social media, think of this page as an **annotated engineering library shelf**: **Tier 1** builds your bedrock mental models in a weekend; **Tier 2** gives you concrete enforcement blueprints (`CaMeL`, `FIDES`, `Progent`, `IsolateGPT`); **Tier 3** connects academic frontiers with verified field disclosures.

## The picture

```mermaid
flowchart LR
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    T1["1 · Tier 1: Must-Read Bedrock<br/>Classics + Core LLM & Agent Models"]:::trusted --> T2["2 · Tier 2: Deep-Dive Architectures<br/>IFC · Dual-LLM · Policy Engines · Classic ML"]:::control
    T2 --> T3["3 · Tier 3: Empirical Field Disclosures & Standards<br/>Wild Breaches · MCP Spec · OWASP / ATLAS"]:::control
```

## How to use this list

### Tier 1 · Must-read bedrock (start here)

| Author / Org | Title & Year | Why it belongs on your desk | Primary source |
|---|---|---|---|
| **Saltzer & Schroeder** | *The Protection of Information in Computer Systems* (`1975`) | Coined Least Privilege, Fail-Safe Defaults, Complete Mediation, and Economy of Mechanism (`F06`) | [`doi:10.1109/PROC.1975.9939`](https://doi.org/10.1109/PROC.1975.9939) |
| **Norm Hardy** | *The Confused Deputy* (`ACM SIGOPS`, Oct 1988) | Three-page classic explaining why ambient authority + cross-domain calls invert permissions (`F10`, `T03`) | [`doi:10.1145/54289.871709`](https://doi.org/10.1145/54289.871709) |
| **James P. Anderson** | *Computer Security Technology Planning Study* (`ESD-TR-73-51`, Oct 1972) | Introduced the **Reference Monitor** concept — tamperproof, always-invoked, verifiable enforcement (`F11`) | [`ande72.pdf` (NIST)](https://csrc.nist.gov/files/pubs/conference/1998/10/08/proceedings-of-the-21st-nissc-1998/final/docs/early-cs-papers/ande72.pdf) |
| **Greshake et al.** | *Not what you've signed up for: Indirect Prompt Injection* (`Feb 2023`) | Defined indirect prompt injection across tool-using LLMs before real breaches hit (`A02`) | [`arXiv:2302.12173`](https://arxiv.org/abs/2302.12173) |
| **Simon Willison** | *The Dual LLM pattern* (`Apr 2023`) & *The lethal trifecta for AI agents* (`Jun 2025`) | Clear architectural vocabulary (`Dual LLM K06`, `Untrusted + Private + Sink = exfil`, `T04`) | [Dual LLM](https://simonwillison.net/2023/Apr/25/dual-llm-pattern/) · [Lethal Trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) |
| **Beurer-Kellner et al.** | *Design Patterns for Securing LLM Agents against Prompt Injections* (`Jun 2025`) | Multi-org practitioner taxonomy of architectural patterns stopping injection without trusting model weights (`D02`) | [`arXiv:2506.08837`](https://arxiv.org/abs/2506.08837) |

### Tier 2 · Deep-dive defenses & classic ML foundations

| Author / Org | Title & Year | Focus area | Primary source |
|---|---|---|---|
| **Dorothy E. Denning** | *A Lattice Model of Secure Information Flow* (`CACM`, May 1976) | Mathematical foundation for provenance labels and non-interference (`F17`, `K13`) | [`doi:10.1145/360051.360056`](https://doi.org/10.1145/360051.360056) |
| **Debenedetti et al.** (`Google / ETH`) | *Defeating Prompt Injections by Design (`CaMeL`)* (`2025`) & *AgentDojo* (`NeurIPS 2024`) | Capability-tagged interpreter tracking control/data flow (`K07`, `L18`) + dynamic benchmark (`K29`) | [`arXiv:2503.18813`](https://arxiv.org/abs/2503.18813) · [`arXiv:2406.13352`](https://arxiv.org/abs/2406.13352) |
| **Costa et al.** (`MSR`) | *Securing AI Agents with Information-Flow Control (`FIDES`)* (`May 2025`) | Dynamic taint tracking + selective hiding primitives (`K08`) | [`arXiv:2505.23643`](https://arxiv.org/abs/2505.23643) |
| **Shi et al.** (`UC Berkeley`) | *Progent: Securing AI Agents with Privilege Control* (`Apr 2025`) | Programmable deterministic policy rules outside tool execution (`K09`) | [`arXiv:2504.11703`](https://arxiv.org/abs/2504.11703) |
| **Wu et al.** (`NDSS 2025`) | *IsolateGPT: An Execution Isolation Architecture for LLM-Based Agentic Systems* | Hub-and-spoke spoke isolation preventing cross-app contamination (`K10`) | [`arXiv:2403.04960`](https://arxiv.org/abs/2403.04960) |
| **Hines et al. / Wallace / Sharma et al.** | *Spotlighting* (`2024`), *Instruction Hierarchy* (`2024`), & *Constitutional Classifiers* (`Jan 2025`) | Input demarcation (`K01`), system privilege training (`K02`), & synthetic rule-based jailbreak classifiers (`K04`) | [`2403.14720`](https://arxiv.org/abs/2403.14720) · [`2404.13208`](https://arxiv.org/abs/2404.13208) · [`2501.18837`](https://arxiv.org/abs/2501.18837) |
| **Chen et al.** (`UC Berkeley`) | *StruQ* (`USENIX Sec 2025`) & *SecAlign* (`ACM CCS 2025`) | Structured prompt channels & preference optimization against injection (`K03`) | [`2402.06363`](https://arxiv.org/abs/2402.06363) · [`2410.05451`](https://arxiv.org/abs/2410.05451) |
| **Zhu / Jia / Liu** | *MELON* (`ICML 2025`), *Task Shield* (`2024`), *DataSentinel* (`IEEE S&P 2025`) | Masked re-execution (`K11`), alignment checks (`K12`), game-theoretic detection (`K05`) | [`2502.05174`](https://arxiv.org/abs/2502.05174) · [`2412.16682`](https://arxiv.org/abs/2412.16682) · [`2504.11358`](https://arxiv.org/abs/2504.11358) |
| **Carlini & Wagner / Athalye / Croce & Hein** | *Evaluating Robustness (`C&W`)* (`S&P 2017`), *Obfuscated Gradients (`BPDA`)* (`ICML 2018`), & *AutoAttack* (`ICML 2020`) | Optimization-based attacks (`L0/L2/Linf` breaking distillation), `BPDA`, & reliable evals (`M01`, `M06`, `K26`) | [`1608.04644`](https://arxiv.org/abs/1608.04644) · [`1802.00420`](https://arxiv.org/abs/1802.00420) · [`2003.01690`](https://arxiv.org/abs/2003.01690) |
| **Nasr, Carlini, Sitawarin, Schulhoff et al.** | *The Attacker Moves Second* (`Oct 2025`) | Adaptive optimization attacks bypassing jailbreak & injection defenses (`K03`, `K05`, `K29`) | [`2510.09023`](https://arxiv.org/abs/2510.09023) |
| **Madry / Cohen / Abadi** | *PGD Adv. Training* (`ICLR 2018`), *Randomized Smoothing* (`ICML 2019`), *DP-SGD* (`CCS 2016`) | Core classic ML robustness & differential privacy foundations (`K26`–`K28`) | [`1706.06083`](https://arxiv.org/abs/1706.06083) · [`1902.02918`](https://arxiv.org/abs/1902.02918) · [`1607.00133`](https://arxiv.org/abs/1607.00133) |
| **Shokri / Carlini (`LiRA`) / Bourtoule (`SISA`)** | *Membership Inference* (`S&P 2017`), *LiRA* (`S&P 2022`), *Machine Unlearning* (`S&P 2021`) | Shadow-model & TPR@low-FPR privacy attacks (`M03`) + exact shard unlearning (`M06`) | [`1610.05820`](https://arxiv.org/abs/1610.05820) · [`2112.03570`](https://arxiv.org/abs/2112.03570) · [`1912.03817`](https://arxiv.org/abs/1912.03817) |
| **Zou / Nasr / Carlini** | *GCG Adversarial Suffixes* (`Jul 2023`), *Training Data Extraction* (`Nov 2023`), *Stealing Production LMs* (`Mar 2024`) | Discrete token jailbreaks (`M01`), verbatim memorization leaks (`M03`), and logprobs/logit-bias projection extraction (`M04`) | [`2307.15043`](https://arxiv.org/abs/2307.15043) · [`2311.17035`](https://arxiv.org/abs/2311.17035) · [`2403.06634`](https://arxiv.org/abs/2403.06634) |
| **Hubinger / Rando & Tramèr** | *Sleeper Agents* (`Jan 2024`) & *RLHF Universal Jailbreak Backdoors* (`ICLR 2024`) | Persistent training-time backdoors (`M02`) and preference-data poisoning surviving alignment (`P03`) | [`2401.05566`](https://arxiv.org/abs/2401.05566) · [`2310.02975`](https://arxiv.org/abs/2310.02975) |
| **NIST / IETF / Gidney** | *`FIPS 203–205`* (`2024`), *`IR 8547`* (`Oct 2026`), *`RFC 10024`* (`Aug 2026`), & *`<1M Qubit RSA`* (`May 2025`) | Standardized PQC (`ML-KEM`, `ML-DSA`, `SLH-DSA`), hybrid TLS 1.3 (`X25519MLKEM768`), `2030/2035` deprecation, & `20×` qubit drop (`F23`) | [`FIPS 203`](https://doi.org/10.6028/NIST.FIPS.203) · [`IR 8547`](https://doi.org/10.6028/NIST.IR.8547) · [`RFC 10024`](https://datatracker.ietf.org/doc/rfc10024/) · [`2505.15917`](https://arxiv.org/abs/2505.15917) |

### Tier 3 · Research frontier & empirical breach disclosures

| Research / Vendor | Topic | Key takeaway | Primary source |
|---|---|---|---|
| **Zou / Souly / Spracklen et al.** | *PoisonedRAG* (`USENIX Sec 2025`), *Near-Constant LLM Poisoning* (`Oct 2025`), *Package Hallucinations* (`USENIX Sec 2025`) | 5 chunks hijack million-doc RAG (`A12`); ~250 poison docs suffice regardless of model scale (`M02`); repeatable slopsquatting (`A15`) | [`2402.07867`](https://arxiv.org/abs/2402.07867) · [`2510.07192`](https://arxiv.org/abs/2510.07192) · [`2406.10279`](https://arxiv.org/abs/2406.10279) |
| **Invariant Labs** (`Apr–May 2025`) | *MCP Tool Poisoning*, *WhatsApp MCP*, & *GitHub MCP Toxic Flow* | First demonstrations of tool poisoning, rug pulls, and MCP trifecta leaks (`B02`, `B03`) | [Tool Poisoning](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks) · [GitHub MCP](https://invariantlabs.ai/blog/mcp-github-vulnerability) |
| **Oligo / Cymulate / JFrog / Trail of Bits / Noma** | `CVE-2025-49596` (`MCP Inspector`), `CVE-2025-53109/53110`, *Sleepy Pickle* (`Jun 2024`), `ForcedLeak` | Classic localhost/path/pickle-deserialization/CSP flaws weaponized across AI tooling (`B11`, `B12`, `B13`, `M05`) | [Oligo Inspector](https://www.oligo.security/blog/critical-rce-vulnerability-in-anthropic-mcp-inspector-cve-2025-49596) · [Sleepy Pickle](https://blog.trailofbits.com/2024/06/11/exploiting-ml-models-with-pickle-file-attacks-part-1/) · [Noma ForcedLeak](https://noma.security/blog/forcedleak-agent-risks-exposed-in-salesforce-agentforce/) |
| **Anthropic Threat Intel** (`Nov 2025`) | *Disrupting `GTG-1002`* | First documented AI-orchestrated cyber-espionage campaign (`B14`, `A23`) | [Anthropic Disclosure](https://www.anthropic.com/news/disrupting-AI-espionage) |
| **IETF OAuth & MCP Auth Spec (`2025-11-25`)** | `RFC 8693`, `RFC 8707`, `RFC 9449`, `MCP Spec (2025-11-25)`, & OWASP LLM/Agentic | Production authorization primitives (`RFC 9728` + `CIMD` in MCP Auth) and standardized threat taxonomies (`D07`, `D16`, `004`) | [MCP Spec `2025-11-25`](https://modelcontextprotocol.io/specification/2025-11-25) · [`RFC 8707`](https://www.rfc-editor.org/rfc/rfc8707) · [OWASP Agentic](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) |
| **Stevens / Straznickas / Fluri / Bernstein / Zhao** (`2024–2026`) | *`Salsa Fresca`*, *`HAWK` Key Recovery*, *`CryptanalysisBench`*, *`KyberSlash`*, & *`ML-DSA` SCA* | Empirical AI-vs-PQC boundary: sparse-LWE ML attacks vs intact NIST math, AI-assisted candidate reduction (`HAWK`), & live timing/DL-SCA bugs (`F23`) | [`2402.01082`](https://arxiv.org/abs/2402.01082) · [`2026/1593`](https://eprint.iacr.org/2026/1593) · [`2607.18538`](https://arxiv.org/abs/2607.18538) · [`2024/1049`](https://eprint.iacr.org/2024/1049) · [`2026/056`](https://eprint.iacr.org/2026/056) |

## 🔁 Classic analog · 🤖 Why it matters for AI

Classic security reading lists centered on Saltzer & Schroeder (`1975`), Anderson (`1972`), Denning (`1976`), and Hardy (`1988`) remain directly explanatory half a century later: nearly every high-impact agentic compromise (`B01`–`B18`) turns out to violate one of those exact theorems inside natural-language wrappers.

## Common misconceptions

- **"Reading prompt-injection blog posts is enough to understand AI security."** → False. Classic infrastructure, OAuth (`RFC 8693/8707`), browser SOP (`F15`), and IFC (`F17`) drive far more durable engineering fixes than prompt tweaks.
- **"Academic papers like `CaMeL` or `FIDES` don't matter for shipping apps today."** → False. Even before deploying full compilers, borrowing their core invariants — separating quarantined parsers (`K06`), propagating taint (`K13`), and binding tokens (`K20`) — transforms real system reliability (`Part 8`).

## ✅ Check yourself

<details><summary>Question 1: Which two non-AI papers explain almost every multi-agent and MCP confused-deputy bug (`A11`, `A18`)?</summary>

Norm Hardy's *The Confused Deputy* (`1988`) and James P. Anderson's *Computer Security Technology Planning Study* (`1972`, Reference Monitor), alongside Dorothy Denning's *Lattice Model of Secure Information Flow* (`1976`).

</details>

<details><summary>Question 2: Where should an engineer look for empirical benchmarks evaluating indirect injection on tool-using agents?</summary>

**AgentDojo** (`Debenedetti et al., arXiv:2406.13352`, NeurIPS 2024) pairs realistic workspace/banking/Slack agent tool tasks with adversarial attacks measuring both security and benign utility (`K29`).

</details>

<details><summary>Question 3: Which two companion taxonomies map this entire primer to industry compliance?</summary>

[004 · Rosetta Stone Crosswalk](../00-start-here/004-rosetta-stone-crosswalk.md) and [D16 · Standards & governance map](../07-defenses/operating/D16-standards-map.md).

</details>

## Further reading

- Full chapter-by-chapter mappings live in [004 · Rosetta Stone Crosswalk](../00-start-here/004-rosetta-stone-crosswalk.md) and our 18 real incident teardowns in [Part 6 · Breach Anatomies](../06-breach-anatomies/README.md).

---
<!-- BEGIN:NAV -->
[⬅ Prev: X04 · Glossary](glossary.md) · [📚 Part 9](README.md) · [Next: X06 · Tools by defense layer ➡](tools-by-defense-layer.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
