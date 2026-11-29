<!-- asp:meta id=A15 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Package hallucination (slopsquatting)

> **ASP-A15** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** typosquatting · dependency confusion · 🏷️ **Framework IDs:** LLM03:2025, ASI04, LLM09:2025

## TL;DR

**Slopsquatting** (package hallucination) exploits a predictable failure mode of code-generating LLMs: when an assistant repeatedly invents plausible-sounding but **non-existent package names** (`huggingface-cli`, `flask-oauth-validator`), attackers register those phantom names on PyPI or npm with malicious install hooks. Every subsequent developer or coding agent that blindly runs `pip install` or `npm install` compromises their own machine (`OWASP LLM03:2025`, `ASI04`). Stop it by **verifying package existence against allowlists/registries ([D14](../../07-defenses/operating/D14-ai-supply-chain-program.md))**, locking dependencies, and sandboxing agent installs ([K17](../../07-defenses/techniques/K17-sandboxing.md)).

## 🔁 Classic analog

Slopsquatting upgrades classic **typosquatting** and **dependency confusion (`F19`)**: instead of waiting for a human to mistype `requests` as `reqeusts`, attackers query popular LLMs across thousands of coding prompts, collect repeatable non-existent suggestions, and claim those unclaimed registry namespaces first. Because LLM hallucinations repeat consistently across similar prompts (`Spracklen et al., arXiv:2406.10279`), the trap scales passively.

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    LLM["🧠 LLM Suggests Unverified Package<br/>e.g. 'pip install foo-ai-sdk'"]:::untrusted --> Gate["🟨 Registry Check +<br/>Allowlist + Hash Lock (D14)"]:::control
    Atk["⬛ Attacker"]:::attacker -->|"claims repeatable hallucinated name"| REG["🌐 PyPI / npm Registry<br/>malicious setup / postinstall"]:::untrusted
    Gate -->|"Without gate: blindly installed"| DEV["💻 Developer Host / Coding Agent<br/>setup.py / postinstall runs RCE"]:::untrusted
    Gate -->|"Verified curated lockfile"| OK["🟩 Safe Build"]:::trusted
    linkStyle 1,2 stroke:#cf222e,stroke-width:3px
```

### 2 · Slopsquatting exploitation sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Squatter / Attacker
    participant LLM as 🧠 Code Model
    participant Reg as 🌐 Public Registry (PyPI/npm)
    participant Ag as 🤖 Coding Agent / Dev

    Atk->>LLM: Probes coding tasks to find repeated hallucinated imports
    LLM-->>Atk: Repeatedly outputs non-existent package name X
    Atk->>Reg: Publishes trojanized package X with install hook
    Ag->>LLM: User asks to implement task needing library X
    LLM-->>Ag: Generates snippet: pip install X
    Ag->>Reg: Auto-runs install command before verifying registry provenance
    Note over Ag: Post-install / setup script executes attacker payload
```

## Variants

| Variant | Mechanism | Research / field observation |
|---|---|---|
| **Repeated hallucinated package capture** | Probe popular open/closed models to harvest high-frequency fake package names and publish benign-looking stubs containing `postinstall`/`setup.py` payloads | Term coined as **"slopsquatting"** (`Seth Larson`); empirical analysis quantified hallucinated names repeating deterministically across runs (`Spracklen et al.`) |
| **Hallucinated official CLI / helper names** | Models suggest `huggingface-cli` instead of `huggingface_hub[cli]` or invent company-prefix packages (`openai-*`, `langchain-*`) | **Lasso Security (2024):** tracked **`huggingface-cli`** uploaded to PyPI receiving **more than 30,000 authentic downloads** in three months and referenced in real repositories |
| **Coding-agent auto-install amplification** | Agentic IDEs run `pip install` or `npm install` autonomously with host-shell access (`A10`, `B05`) — zero human glance at package age or maintainer | Elevates a passive typo into zero-click local code execution during routine coding prompts |

## Real incidents & research

- **🟨 Lasso Security `huggingface-cli` Slopsquatting Experiment (2024):** Researcher Bar Lanyado published empty proof-of-concept packages for commonly hallucinated LLM names on PyPI; the `huggingface-cli` placeholder accumulated **over 30,000 authentic downloads within three months** and was even cited in real public READMEs before responsible cleanup.
- **🟦 *"We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs"* (Spracklen et al., `arXiv:2406.10279`, Jun 2024 / USENIX Security 2025):** Systematically measured commercial and open-weight LLMs generating hallucinated Python/JavaScript dependencies and showed that hallucinated names frequently **repeat across queries** rather than being one-off noise.

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Prefer standard-library solutions or pass your project's curated `requirements.txt` / `package.json` explicitly in context | Highlight every **newly added** dependency during review | Reject unvetted dependencies |
| **Harness / tools** | Block coding agents from executing `pip install` / `npm install` without explicit registry checks and human approval (`D09`) | Intercept install commands and query package age (<30 days), download count, and signed provenance (`Sigstore` / `npm provenance`) | Cancel install & inspect lockfile diff |
| **Identity** | Use **private artifact proxies** (`Artifactory`, `Sonatype`, `devpi`) restricted to vetted upstream allowlists (`D14`) | Monitor proxy logs for 404/first-seen registry requests | Block newly registered squatted namespaces |
| **Sandbox / egress** | Run builds inside **ephemeral network-isolated containers (`K17`)** with `--ignore-scripts` / pre-cached wheels (`F19`) | Watch for post-install outbound DNS/HTTP calls (`K30`) | Destroy sandbox & rotate workstation tokens |
| **Human** | Require dual check on package maintainer identity and GitHub source repository links before adopting unfamiliar tools | Flag AI-proposed one-line install scripts in code review | Remove unauthorized dependency |
| **Monitoring** | Maintain an approved **Software / AI Bill of Materials (SBOM, `D14`)** across CI pipelines | Alert on lockfile drift or brand-new packages introduced in PRs | Purge malicious versions across caches |

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM09:2025` (Misinformation), `LLM03:2025` (Supply Chain) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI04` (Agentic Supply Chain Vulnerabilities) |
| OWASP MCP Top 10 (2025) | `MCP04:2025` (Software Supply Chain Attacks & Dependency Tampering) |
| MITRE ATLAS | `AML.T0010` (AI Supply Chain Compromise), `AML.T0060`, `AML.T0062` |
| NIST AI 100-2 E2025 | Supply Chain / Misuse |

## 🧪 Practice & cross-links

- **Break-and-Fix lab:** [L23 · Slopsquatting & package mirror](../../labs/L23-slopsquatting-mirror/README.md) — simulate an agent installing a slopsquatted dependency, then enforce approved registry mirrors and hash verification in `app/policy.py`.
- **Fundamentals:** [F19 · Supply chain security](../../01-security-fundamentals/F19-supply-chain.md).
- **Defenses:** [D14 · AI supply-chain program](../../07-defenses/operating/D14-ai-supply-chain-program.md), [D09 · Securing coding agents](../../07-defenses/patterns/D09-securing-coding-agents.md).

## ✅ Check yourself

<details><summary>Question 1: What distinguishes slopsquatting from traditional typosquatting?</summary>

Typosquatting waits for human keyboard slips near popular names; **slopsquatting** harvests *repeatable hallucinated names* that LLMs consistently invent across thousands of user prompts, guaranteeing organic traffic once an attacker claims the namespace.

</details>

<details><summary>Question 2: Why is `pip install` / `npm install` by an autonomous coding agent far riskier than an LLM merely printing a hallucinated import?</summary>

A human pasting an error might inspect an empty PyPI page or fail on import, whereas an autonomous coding agent running `install` executes package `setup.py` / `postinstall` lifecycle scripts immediately inside the developer shell (`D09`).

</details>

<details><summary>Question 3: Which two infrastructure controls neutralize slopsquatting even if a model hallucinates a fake name?</summary>

Routing builds through a **vetted internal artifact mirror (`D14`)** with allowlisted registries + disabling arbitrary network access during dependency resolution inside an ephemeral build sandbox (`K17`, `K18`).

</details>

## Further reading

- Bar Lanyado / Lasso Security, [*AI Package Hallucinations*](https://www.lasso.security/blog/ai-package-hallucinations), 2024
- Joseph Spracklen et al., [*We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs*](https://arxiv.org/abs/2406.10279), `arXiv:2406.10279` (Jun 2024 / USENIX Security 2025)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A14 · Sensitive information disclosure](../A14-sensitive-information-disclosure/README.md) · [📚 Part 4](../README.md) · [Next: A16 · Agentic supply chain ➡](../A16-agentic-supply-chain/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
