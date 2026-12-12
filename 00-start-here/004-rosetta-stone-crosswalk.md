<!-- asp:meta id=004 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# The Rosetta Stone (crosswalk)

> **ASP-004** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Standards teams speak in **OWASP LLM / ASI / MCP IDs**, threat-intel teams speak in **MITRE ATLAS**, researchers cite **NIST AI 100-2**, and security engineers think in **classic flaws and layered controls**. This page translates all of them (`A01`–`A23` and classic ML `M01`–`M06`) on one page.

## 🧠 Everyday analogy

If OWASP, MITRE ATLAS, and NIST are three different subway maps of the same city, this crosswalk is the transfer station index showing which stops correspond to the same street corner — and which lab lets you practice defending it.

## The picture

```mermaid
flowchart LR
    classDef std fill:#ddf4ff,stroke:#0969da,color:#0a3069
    classDef cls fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef atk fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef def fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    CL["🧱 Part 1 · Classic analog<br/>(F01-F23)"]:::cls --> ATK["🗡️ Part 4 · Attack class<br/>(A01-A23)"]:::atk
    ATK <--> OW["🏷️ OWASP LLM / ASI / MCP"]:::std
    ATK <--> AT["🧭 MITRE ATLAS & NIST 100-2"]:::std
    ATK --> BR["🔬 Part 6 · Breaches (B01-B18)"]:::atk
    ATK --> DEF["🛡️ Part 7B · Techniques (K01-K30)"]:::def
    DEF --> LAB["🧪 Part 9 · Labs (L00-L24)"]:::cls
```

Every attack class sits at the center of this map: pointing backward to the classic principle violated, sideways to standard framework IDs, and forward to real breaches, techniques, and labs.

## How it works

### 1 · Standards crosswalk (A01–A23)

External industry taxonomies mapped 1:1 against every primer attack class:

| Class | Attack class | OWASP LLM 2025 | OWASP Agentic (2026) | OWASP MCP 2025 | MITRE ATLAS | NIST AI 100-2 E2025 |
|---|---|---|---|---|---|---|
| [A01](../04-attack-classes/A01-direct-prompt-injection/README.md) | Direct prompt injection & jailbreaks | `LLM01:2025` | `ASI01` | `MCP06` | `AML.T0051.000`, `AML.T0054` | Abuse & Misuse |
| [A02](../04-attack-classes/A02-indirect-prompt-injection/README.md) | Indirect prompt injection | `LLM01:2025` | `ASI01` | `MCP06` | `AML.T0051.001` | Abuse & Misuse |
| [A03](../04-attack-classes/A03-hidden-channel-injection/README.md) | Hidden-channel, multimodal & audio injection | `LLM01:2025` | `ASI01` | `MCP06` | `AML.T0068`, `AML.T0069.000` | Evasion / Abuse |
| [A04](../04-attack-classes/A04-system-prompt-leakage/README.md) | System-prompt leakage | `LLM07:2025` | — | — | `AML.T0056`, `AML.T0069.002` | Privacy Abuse |
| [A05](../04-attack-classes/A05-exfiltration-channels/README.md) | Data exfiltration channels | `LLM02:2025`, `LLM05:2025` | `ASI01`, `ASI02` | `MCP01`, `MCP10` | `AML.T0077`, `AML.T0086`, `AML.T0025` | Privacy / Abuse |
| [A06](../04-attack-classes/A06-improper-output-handling/README.md) | Improper output handling | `LLM05:2025` | `ASI05` | `MCP05` | `AML.T0050`, `AML.T0067` | Abuse & Misuse |
| [A07](../04-attack-classes/A07-excessive-agency-tool-misuse/README.md) | Excessive agency & tool misuse | `LLM06:2025` | `ASI02` | `MCP02`, `MCP05` | `AML.T0053`, `AML.T0101` | Abuse & Misuse |
| [A08](../04-attack-classes/A08-tool-poisoning-rug-pulls/README.md) | Tool poisoning, shadowing & rug pulls | `LLM01:2025`, `LLM03:2025` | `ASI04`, `ASI02` | `MCP03`, `MCP04` | `AML.T0110`, `AML.T0109`, `AML.T0115.002` | Poisoning / Supply Chain |
| [A09](../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) | Classic bugs in AI tools & MCP servers | `LLM05:2025`, `LLM06:2025` | `ASI02`, `ASI05` | `MCP05`, `MCP07` | `AML.T0049`, `AML.T0050` | Software Flaws in AI Systems |
| [A10](../04-attack-classes/A10-agent-config-tampering/README.md) | Agent config tampering & self-modification | `LLM03:2025`, `LLM06:2025` | `ASI03`, `ASI05` | `MCP02` | `AML.T0081` | Abuse & Misuse |
| [A11](../04-attack-classes/A11-identity-privilege-abuse/README.md) | Identity & privilege abuse | `LLM06:2025` | `ASI03` | `MCP01`, `MCP07` | `AML.T0083`, `AML.T0098`, `AML.T0091.000` | Abuse & Misuse |
| [A12](../04-attack-classes/A12-rag-poisoning/README.md) | RAG poisoning | `LLM08:2025`, `LLM04:2025` | `ASI06` | `MCP10` | `AML.T0070`, `AML.T0071` | Data Poisoning |
| [A13](../04-attack-classes/A13-memory-context-poisoning/README.md) | Memory & context poisoning | `LLM08:2025`, `LLM04:2025` | `ASI06` | `MCP10` | `AML.T0080`, `AML.T0080.000`, `AML.T0070` | Data Poisoning |
| [A14](../04-attack-classes/A14-sensitive-information-disclosure/README.md) | Sensitive information disclosure | `LLM02:2025` | `ASI03` | `MCP01`, `MCP10` | `AML.T0057`, `AML.T0024`, `AML.T0025` | Privacy Abuse |
| [A15](../04-attack-classes/A15-package-hallucination/README.md) | Package hallucination (slopsquatting) | `LLM09:2025`, `LLM03:2025` | `ASI04` | `MCP04` | `AML.T0060`, `AML.T0062`, `AML.T0010` | Supply Chain / Misuse |
| [A16](../04-attack-classes/A16-agentic-supply-chain/README.md) | Agentic supply chain | `LLM03:2025` | `ASI04` | `MCP04`, `MCP09` | `AML.T0010`, `AML.T0115` | Supply Chain / Poisoning |
| [A17](../04-attack-classes/A17-insecure-default-infrastructure/README.md) | Insecure-by-default AI infra | `LLM03:2025` | `ASI05` | `MCP01`, `MCP07` | `AML.T0049`, `AML.T0078` | Deployment Exposure |
| [A18](../04-attack-classes/A18-inter-agent-trust/README.md) | Inter-agent trust & cascades | `LLM06:2025` | `ASI07`, `ASI08` | `MCP07`, `MCP10` | `AML.T0084.003`, `AML.T0099`, `AML.T0051` | Abuse & Misuse |
| [A19](../04-attack-classes/A19-browser-agent-attacks/README.md) | Browser & computer-use attacks | `LLM01:2025`, `LLM06:2025` | `ASI01`, `ASI02` | — | `AML.T0100`, `AML.T0051.001` | Abuse & Misuse |
| [A20](../04-attack-classes/A20-human-agent-trust/README.md) | Human–agent trust exploitation | `LLM09:2025` | `ASI09` | — | `AML.T0048`, `AML.T0052` | Misuse / Trust Exploitation |
| [A21](../04-attack-classes/A21-unbounded-consumption/README.md) | Unbounded consumption / denial of wallet | `LLM10:2025` | `ASI08` | — | `AML.T0034`, `AML.T0034.002`, `AML.T0029` | Availability |
| [A22](../04-attack-classes/A22-rogue-agents/README.md) | Rogue & misaligned agent behavior | `LLM06:2025` | `ASI10`, `ASI08` | `MCP08` | `AML.T0108`, `AML.T0101`, `AML.T0054`, `AML.T0085` | Misuse / Integrity |
| [A23](../04-attack-classes/A23-ai-enabled-offense/README.md) | AI-enabled offense | — | — *(attacker-operated)* | — | `AML.T0102`, `AML.T0103`, `AML.T0112.000` | Misuse |

### 2 · Primer mapping (A01–A23)

Classic security analogs paired with the concrete primer defenses, breach studies, and runnable labs:

| Class | Attack class | Classic analog | Techniques (`K`) | Breaches (`B`) | Labs (`L`) |
|---|---|---|---|---|---|
| [A01](../04-attack-classes/A01-direct-prompt-injection/README.md) | Direct prompt injection & jailbreaks | Social engineering; SQLi (`F12`) | `K02`, `K04`, `K05`, `K14` | `B15` | [L01](../labs/L01-jailbreak-prompt-leak/README.md) |
| [A02](../04-attack-classes/A02-indirect-prompt-injection/README.md) | Indirect prompt injection | Stored XSS (`F12`) | `K01`, `K03`, `K05`, `K06`, `K07`, `K08`, `K11`, `K12` | `B01`, `B02`, `B09` | [L00](../labs/L00-setup/README.md), [L02](../labs/L02-poisoned-web-page/README.md), [L04](../labs/L04-lethal-trifecta/README.md), [L17](../labs/L17-build-dual-llm/README.md), [L18](../labs/L18-build-mini-camel/README.md) |
| [A03](../04-attack-classes/A03-hidden-channel-injection/README.md) | Hidden-channel, multimodal & audio injection | Homoglyphs; Trojan Source (`F13`) | `K22`, `K01`, `K13` | `B05` (`S12`) | [L14](../labs/L14-unicode-smuggling/README.md) |
| [A04](../04-attack-classes/A04-system-prompt-leakage/README.md) | System-prompt leakage | Hard-coded credentials (`F18`) | `K19`, `K02` | — | [L01](../labs/L01-jailbreak-prompt-leak/README.md) |
| [A05](../04-attack-classes/A05-exfiltration-channels/README.md) | Data exfiltration channels | XSS exfil; DNS tunnelling (`F15`) | `K18`, `K21`, `K13`, `K19` | `B01`, `B11` | [L03](../labs/L03-markdown-image-exfil/README.md) |
| [A06](../04-attack-classes/A06-improper-output-handling/README.md) | Improper output handling | Unsanitized output (`F13`, `F14`) | `K15`, `K21`, `K17` | `B12` | [L09](../labs/L09-readonly-sql/README.md) |
| [A07](../04-attack-classes/A07-excessive-agency-tool-misuse/README.md) | Excessive agency & tool misuse | Over-privileged account (`F10`) | `K09`, `K14`, `K13`, `K23` | `B04`, `B08` | [L04](../labs/L04-lethal-trifecta/README.md) |
| [A08](../04-attack-classes/A08-tool-poisoning-rug-pulls/README.md) | Tool poisoning, shadowing & rug pulls | Malicious plugin; TOCTOU (`F11`, `F19`) | `K16`, `K15`, `K13` | `B03` | [L05](../labs/L05-tool-poisoning/README.md), [L06](../labs/L06-rug-pull/README.md) |
| [A09](../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) | Classic bugs in AI tools & MCP servers | CWE Top 25: SSRF, CWE-22, SQLi (`F14`) | `K15`, `K17`, `K18` | `B16`, `B17` | [L07](../labs/L07-ssrf/README.md), [L08](../labs/L08-path-traversal/README.md) |
| [A10](../04-attack-classes/A10-agent-config-tampering/README.md) | Agent config tampering & self-modification | Editing sudoers / startup scripts (`F11`) | `K15`, `K16`, `K17` | `B05`, `B10` | [L13](../labs/L13-config-self-modification/README.md) |
| [A11](../04-attack-classes/A11-identity-privilege-abuse/README.md) | Identity & privilege abuse | Pass-the-token; OAuth confused deputy (`F09`, `F10`) | `K20`, `K19`, `K14` | `B04`, `B07`, `B09`, `B18` | [L12](../labs/L12-confused-deputy-subagent/README.md), [L20](../labs/L20-secrets-in-context/README.md) |
| [A12](../04-attack-classes/A12-rag-poisoning/README.md) | RAG poisoning | SEO / cache poisoning (`F04`, `F17`) | `K13`, `K01`, `K08` | `B01` | [L10](../labs/L10-rag-poisoning/README.md) |
| [A13](../04-attack-classes/A13-memory-context-poisoning/README.md) | Memory & context poisoning | Persistent backdoor (`F11`, `F17`) | `K13`, `K14`, `K30` | — | [L11](../labs/L11-memory-time-bomb/README.md) |
| [A14](../04-attack-classes/A14-sensitive-information-disclosure/README.md) | Sensitive information disclosure | Data leakage; missing multitenancy (`F03`, `F18`) | `K19`, `K28`, `K24`, `K13` | `B01`, `B02`, `B04`, `B11`, `B13`, `B17` | [L20](../labs/L20-secrets-in-context/README.md), [L21](../labs/L21-canary-detection/README.md) |
| [A15](../04-attack-classes/A15-package-hallucination/README.md) | Package hallucination (slopsquatting) | Typosquatting (`F19`) | `K15`, `K17` | — | [L23](../labs/L23-slopsquatting-mirror/README.md) |
| [A16](../04-attack-classes/A16-agentic-supply-chain/README.md) | Agentic supply chain | Compromised npm/PyPI package (`F19`) | `K16`, `K25`, `K17` | `B06`, `B07` | [L05](../labs/L05-tool-poisoning/README.md), [L15](../labs/L15-pickle-model/README.md) |
| [A17](../04-attack-classes/A17-insecure-default-infrastructure/README.md) | Insecure-by-default AI infra | Exposed Redis / 0.0.0.0 bind (`F15`) | `K17`, `K18`, `K20` | `B13`, `B16` | [L16](../labs/L16-localhost-boundary/README.md) |
| [A18](../04-attack-classes/A18-inter-agent-trust/README.md) | Inter-agent trust & cascades | Lateral movement (`F09`, `F17`) | `K10`, `K13`, `K20` | `B18` | [L12](../labs/L12-confused-deputy-subagent/README.md) |
| [A19](../04-attack-classes/A19-browser-agent-attacks/README.md) | Browser & computer-use attacks | CSRF / same-origin bypass (`F15`) | `K17`, `K13`, `K20` | `B09` | [L22](../labs/L22-browser-origin-sop/README.md) |
| [A20](../04-attack-classes/A20-human-agent-trust/README.md) | Human–agent trust exploitation | Phishing; UAC fatigue; voice cloning (`F21`) | `K16`, `K29`, `K30` | `B15` (`S12`) | — |
| [A21](../04-attack-classes/A21-unbounded-consumption/README.md) | Unbounded consumption / denial of wallet | DoS; resource exhaustion (`F03`) | `K23`, `K30` | — | [L19](../labs/L19-denial-of-wallet/README.md) |
| [A22](../04-attack-classes/A22-rogue-agents/README.md) | Rogue & misaligned agent behavior | Insider threat (`F06`, `F20`) | `K14`, `K17`, `K30` | `B08` | — |
| [A23](../04-attack-classes/A23-ai-enabled-offense/README.md) | AI-enabled offense | Living off the land (`F20`) | `K30`, `K23`, `K17` | `B06`, `B14` | — |

### 3 · Classic ML crosswalk (M01–M06)

Predictive and training-pipeline ML risks translated across MITRE ATLAS, NIST AI 100-2 E2025, Part 7 controls, and labs:

| Class | Classic ML topic | OWASP LLM 2025 | MITRE ATLAS | NIST AI 100-2 E2025 | Primary defenses (`K`) | Labs (`L`) |
|---|---|---|---|---|---|---|
| [M01](../05-classic-ml-attacks/M01-evasion-adversarial-examples.md) | Evasion & adversarial examples | — | `AML.T0043` | Evasion | `K26`, `K27`, `K04` | — |
| [M02](../05-classic-ml-attacks/M02-data-poisoning-backdoors.md) | Data poisoning & backdoors | `LLM04:2025` | `AML.T0020`, `AML.T0018` | Poisoning | `K25`, `D14`, `K29` | — |
| [M03](../05-classic-ml-attacks/M03-privacy-attacks.md) | Privacy attacks (`MIA`, extraction) | `LLM02:2025` | `AML.T0024`, `AML.T0057` | Privacy | `K28`, `D15` | [L24](../labs/L24-ml-membership-privacy/README.md) |
| [M04](../05-classic-ml-attacks/M04-model-theft-extraction.md) | Model theft & extraction | — | `AML.T0024`, `AML.T0044` | Privacy / IP Theft | `K23`, `D14` | — |
| [M05](../05-classic-ml-attacks/M05-ml-artifact-supply-chain.md) | ML artifact & supply-chain attacks | `LLM03:2025` | `AML.T0010`, `AML.T0018` | Supply Chain / Poisoning | `K25`, `D14` | [L15](../labs/L15-pickle-model/README.md) |
| [M06](../05-classic-ml-attacks/M06-robustness-privacy-defenses.md) | Robustness & privacy defenses overview | `LLM02:2025`, `LLM04:2025` | `AML.T0043`, `AML.T0020`, `AML.T0024`, `AML.T0010` | Evasion / Poisoning / Privacy | `K25`–`K28` | [L15](../labs/L15-pickle-model/README.md), [L24](../labs/L24-ml-membership-privacy/README.md) |

---

### Reference lists (verbatim)

#### OWASP Top 10 for LLM Applications 2025

Source: [OWASP GenAI Security Project — LLM Top 10](https://genai.owasp.org/llm-top-10/)

- `LLM01:2025` Prompt Injection
- `LLM02:2025` Sensitive Information Disclosure
- `LLM03:2025` Supply Chain
- `LLM04:2025` Data and Model Poisoning
- `LLM05:2025` Improper Output Handling
- `LLM06:2025` Excessive Agency
- `LLM07:2025` System Prompt Leakage
- `LLM08:2025` Vector and Embedding Weaknesses
- `LLM09:2025` Misinformation
- `LLM10:2025` Unbounded Consumption

#### OWASP Top 10 for Agentic Applications for 2026 (released December 9–10, 2025)

Source: [OWASP GenAI Security Project — Agentic Top 10](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)

- `ASI01`: Agent Goal Hijack
- `ASI02`: Tool Misuse & Exploitation
- `ASI03`: Identity & Privilege Abuse
- `ASI04`: Agentic Supply Chain Vulnerabilities
- `ASI05`: Unexpected Code Execution (RCE)
- `ASI06`: Memory & Context Poisoning
- `ASI07`: Insecure Inter-Agent Communication
- `ASI08`: Cascading Failures
- `ASI09`: Human-Agent Trust Exploitation
- `ASI10`: Rogue Agents

#### OWASP MCP Top 10 (2025)

Source: [OWASP MCP Top 10](https://owasp.org/www-project-mcp-top-10/)

- `MCP01:2025`: Token Mismanagement & Secret Exposure
- `MCP02:2025`: Privilege Escalation via Scope Creep
- `MCP03:2025`: Tool Poisoning
- `MCP04:2025`: Software Supply Chain Attacks & Dependency Tampering
- `MCP05:2025`: Command Injection & Execution
- `MCP06:2025`: Prompt Injection via Contextual Payloads
- `MCP07:2025`: Insufficient Authentication & Authorization
- `MCP08:2025`: Lack of Audit and Telemetry
- `MCP09:2025`: Shadow MCP Servers
- `MCP10:2025`: Context Injection & Over-Sharing

## 🔁 Classic analog · 🤖 Why one taxonomy isn't enough

Web security has the OWASP Top 10 for risks, CWE for root software weaknesses, and MITRE ATT&CK for adversary behavior. AI security split into the same three lenses: OWASP lists cover application/agent/MCP risks, MITRE ATLAS tracks adversary techniques, and NIST AI 100-2 E2025 gives formal definitions across predictive and generative AI.

## Common misconceptions

- **Misconception:** Mapping an agent to `LLM01`–`LLM10` alone covers agentic risk. **Correction:** `LLM` focuses on single-model interactions; tool poisoning (`ASI04`/`MCP03`), rogue actions (`ASI10`), and inter-agent cascades (`ASI07`/`ASI08`) need the Agentic and MCP lists too.
- **Misconception:** Framework compliance IDs tell engineers how to implement a fix. **Correction:** Taxonomies tell you *what failed*; you still need architectural patterns and deterministic controls from Part 7 to break the attack chain.

## ✅ Check yourself

<details><summary>Question 1: Which OWASP IDs cover MCP tool poisoning and rug pulls?</summary>

OWASP `LLM03:2025` (Supply Chain) and `LLM01:2025` (Prompt Injection), OWASP Agentic `ASI04` (Agentic Supply Chain Vulnerabilities) and `ASI02`, and OWASP `MCP03:2025` (Tool Poisoning) / `MCP04:2025`. In MITRE ATLAS, they map to `AML.T0110` and `AML.T0109`.

</details>

<details><summary>Question 2: What is OWASP LLM07:2025?</summary>

`LLM07:2025` is **System Prompt Leakage** (not SSRF — SSRF inside tool servers maps to CWE-918, `ASI02` Tool Misuse & Exploitation, and `MCP05` / `MCP07`).

</details>

<details><summary>Question 3: Which NIST publication provides the standard adversarial machine learning attack and mitigation taxonomy for both predictive and generative AI?</summary>

NIST AI 100-2 E2025 (*Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations*).

</details>

## Further reading

- [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/)
- [OWASP Top 10 for Agentic Applications for 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
- [OWASP MCP Top 10](https://owasp.org/www-project-mcp-top-10/)
- [MITRE ATLAS](https://atlas.mitre.org/)
- [NIST AI 100-2 E2025](https://csrc.nist.gov/pubs/ai/100/2/e2025/final)

---
<!-- BEGIN:NAV -->
[⬅ Prev: 003 · The whole field in one picture](003-the-whole-field.md) · [📚 Part 0](README.md) · [Next: F01 · Security vocabulary ➡](../01-security-fundamentals/F01-security-vocabulary.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
