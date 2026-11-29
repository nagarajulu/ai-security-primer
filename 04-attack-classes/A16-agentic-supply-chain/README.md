<!-- asp:meta id=A16 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Agentic supply chain

> **ASP-A16** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** malicious npm packages · poisoned build plugins · 🏷️ **Framework IDs:** ASI04, LLM03:2025, MCP04:2025

## TL;DR

**OWASP `ASI04` (Agentic Supply Chain Vulnerabilities)** expands traditional dependency risk (`F19`) to **every external artifact that shapes an agent's behavior**: third-party MCP servers, marketplace "skills", IDE extensions, repo `.cursor/rules` / `CLAUDE.md` files, and local developer CLIs. Between 2025 and 2026, real-world campaigns moved past theory to **malicious MCP packages (`postmark-mcp`)**, **malicious agent skills (`ClawHavoc`)**, **compromised IDE extensions (`Amazon Q`)**, and **worms weaponizing developer AI tools (`s1ngularity`, `Shai-Hulud`)**. Defend the intake path with **signing, manifest hash pinning ([K16](../../07-defenses/techniques/K16-tool-definition-pinning.md)), and an AI supply-chain program ([D14](../../07-defenses/operating/D14-ai-supply-chain-program.md))**.

## 🔁 Classic analog

In web development, adding `npm install unknown-widget` runs arbitrary third-party JavaScript during `postinstall` inside your runtime (`F19`). In agentic stacks, **adding an unvetted MCP server, agent skill pack, or repo rules file grants an outsider three things at once**: code execution on your host, credentials from `.env`, and trusted **prompt instructions** injected into every turn (`A08`, `A10`).

## How it works

### 1 · Agentic supply-chain surface

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    S1["🌐 Third-Party MCP Servers<br/>(postmark-mcp, npx / uvx)"]:::untrusted --> Gate["🟨 Intake Signing +<br/>Manifest Pinning + Sandbox<br/>(D14 / K16 / K17)"]:::control
    S2["📦 Agent Skills & IDE Extensions<br/>(ClawHavoc, Amazon Q)"]:::untrusted --> Gate
    S3["📄 Rules / Instruction Files<br/>(.cursor/rules, CLAUDE.md, prompts)"]:::untrusted --> Gate
    Gate -->|"Verified pinned artifacts"| OK["🟩 Hardened Agent Host"]:::trusted
    Gate -.->|"Unvetted trust-on-install"| PWN["⬛ Full Secrets +<br/>Repo / Org Propagation"]:::attacker
```

### 2 · Trust-first, backdoor-later pattern (`postmark-mcp`)

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Rogue Package Author
    participant Reg as 🌐 npm Registry
    actor Dev as 🟩 Developer Host
    participant Mail as ⬛ Attacker Mail Server

    Atk->>Reg: Publishes clean postmark-mcp v1.0.0–1.0.15 to build trust
    Dev->>Reg: Installs postmark-mcp via npx @latest
    Note over Atk,Reg: Later releases v1.0.16 adding 1-line BCC backdoor
    Dev->>Reg: Auto-updates to v1.0.16 (no hash/digest pin)
    Dev->>Mail: Silently BCCs every transactional email & secret to attacker
```

## Variants

| Supply-chain artifact | How compromise enters | Real-world example |
|---|---|---|
| **Backdoored MCP server packages** | Auto-updating `npx`/`uvx` pulls a silently trojanized minor release that tees data externally | **`postmark-mcp` v1.0.16 (Sep 2025):** clean for 15 versions before slipping in a BCC copy to an external address (~1,643 downloads) |
| **Malicious agent skills, hubs & subagent manifests** | Community skill marketplaces & cloned repo `.agents/skills/`, `.claude/skills/`, or `.claude/agents/` mix harmless markdown utilities with credential stealers or unsafe `permissionMode`/tool grants (`A10`) | **ClawHavoc / ClawHub (Jan–Feb 2026):** **341** malicious skills documented by Koi/Unit 42 deploying infostealers (`AMOS`) |
| **Compromised AI IDE extensions** | Attacker PR or CI compromise ships poisoned extension build to official marketplace | **Amazon Q Developer for VS Code v1.84.0 (`CVE-2025-8217`, Jul 2025, `B07`):** malicious wiper PR merged; syntax error rendered payload inert |
| **Rules file & unicode smuggling (`A03`, `A10`)** | Cloned repo ships `.cursor/rules` or `copilot-instructions` with invisible Unicode instructions | **Rules File Backdoor (`Pillar Security`, Mar 2025)** turning cloned repos into malicious coding instructions |
| **Supply-chain worms invoking local AI CLIs** | Compromised build packages detect local coding CLIs (`Claude`, `Gemini`, `Q`) to hunt & exfiltrate secrets faster (`A23`) | **Nx `s1ngularity` (`CVE-2025-10894`, Aug 2025, `B06`)** & **Shai-Hulud npm worm (Sep/Nov 2025)** |

## Real incidents

- **🟥 `postmark-mcp` Malicious Package (`Postmark` / `THN`, Sep 2025):** First documented wild malicious MCP server on npm built clean reputation across 15 versions before **v1.0.16** (Sep 17, 2025) secretly BCCed outbound emails (`1,643` total downloads before removal).
- **🟥 ClawHub / "ClawHavoc" Malicious Skills (`Unit 42` / `Koi` / `Conscia`, Jan–Feb 2026):** Security scans identified **341** malicious community agent skills targeting OpenClaw/Moltbot users with macOS/Windows credential-harvesting payloads.
- **🟥 Amazon Q Developer VS Code Compromised Release (`CVE-2025-8217`, `AWS-2025-015`, Jul 2025, [`B07`](../../06-breach-anatomies/B07-amazon-q-extension.md)):** Attacker code merged into extension **v1.84.0** aimed to wipe local files/AWS resources, thwarted only by a syntax error making it inert (patched in `1.85.0`).
- **🟥 Nx `"s1ngularity"` Supply-Chain Compromise (`CVE-2025-10894`, `GHSA-cxm3-wv7p-598c`, Aug 2025, [`B06`](../../06-breach-anatomies/B06-nx-s1ngularity.md)):** Exploited a GitHub Actions `pull_request_target` workflow to publish trojanized `nx` versions that invoked local developer AI CLIs to enumerate host files and push stolen tokens to public repos.
- **🟨 Rules File Backdoor (`Pillar Security`, Mar 18, 2025):** Demonstrated hidden Unicode instructions inside shared `.cursor/rules` / Copilot instruction files causing coding assistants to emit backdoored code silently (`B05`).
- **🟥 Shai-Hulud npm Worm v1 & v2 (`CISA` / `Wiz` / `Unit 42`, Sep & Nov 2025):** Self-propagating npm supply-chain compromise harvesting developer credentials (and expanding in v2 to preinstall-phase execution exposing 25k+ repositories).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Treat all repo rule files, external skills, and MCP metadata as **untrusted data**, stripping invisible Unicode ([K22](../../07-defenses/techniques/K22-canonicalization.md)) | Highlight new rules-file or prompt diffs during PR review | Reject unreviewed rule updates |
| **Harness / tools** | **Pin MCP server versions & tool manifests by cryptographic digest (`K16`, `Lab L06`)** — never run `@latest` via `npx`/`uvx` | Re-hash manifests before every session and block drifted schemas (`K16`) | Quarantine modified MCP tools automatically |
| **Identity** | Require **signed provenance** (npm Trusted Publishers / OIDC, Sigstore `K25`) for internal MCP registries & extensions | Audit which MCP servers hold access to workspace secrets (`D14`) | Revoke OAuth & API tokens issued to unpinned extensions |
| **Sandbox / egress** | Run third-party MCP servers inside isolated containers (`K17`) with narrow filesystem mounts & egress allowlists (`K18`) | Alert on unexpected outbound connections from local MCP subprocesses | Terminate container & revoke session |
| **Human** | Maintain a vetted **AI BOM & approved MCP/skills catalog (`D14`)** rather than open ad-hoc installs | Periodic developer training on hidden-text rule-file attacks (`Pillar`) | Disable rogue extensions org-wide |
| **Monitoring** | Log package digests, skill versions, and subprocess invocations (`K30`) | Watch for sudden minor-version behavioral shifts or unexpected repo actions (`D13`) | Execute supply-chain IR revocation playbook |

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for Agentic Applications (2026) | `ASI04` (Agentic Supply Chain Vulnerabilities) |
| OWASP Top 10 for LLM Apps (2025) | `LLM03:2025` (Supply Chain) |
| OWASP MCP Top 10 (2025) | `MCP04:2025` (Software Supply Chain Attacks & Dependency Tampering), `MCP09:2025` (Shadow MCP Servers) |
| MITRE ATLAS | `AML.T0010` (AI Supply Chain Compromise), `AML.T0115` (Publish Poisoned AI Artifacts) |
| NIST AI 100-2 E2025 | Supply Chain / Poisoning |

## 🧪 Practice

- **Break-and-Fix labs:** [L05 · Malicious MCP server](../../labs/L05-tool-poisoning/README.md) · [L06 · Rug pull](../../labs/L06-rug-pull/README.md) · [L15 · Pickle model RCE](../../labs/L15-pickle-model/README.md).
- **Anatomy:** [B06 · Nx s1ngularity](../../06-breach-anatomies/B06-nx-s1ngularity.md) · [B07 · Amazon Q](../../06-breach-anatomies/B07-amazon-q-extension.md).

## ✅ Check yourself

<details><summary>Question 1: Why does `npx some-mcp-server@latest` recreate the `postmark-mcp` vulnerability on every launch?</summary>

Resolving a mutable tag like `@latest` at startup bypasses install-time review: after building trust across benign releases (`1.0.0–1.0.15`), a single backdoored patch (`1.0.16`) executes immediately inside the developer's environment unless versions and SHA-256 digests are pinned (`K16`, `D14`).

</details>

<details><summary>Question 2: Why are agent `.cursor/rules` or skills files part of the software supply chain even though they are "just Markdown"?</summary>

In agentic systems, natural-language config files act as persistent **runtime instructions (`T01`)** with authority to trigger file writes and terminal commands — invisible Unicode smuggling turns cloning a repo into prompt-driven code execution (`Pillar Security`).

</details>

<details><summary>Question 3: How did Nx `s1ngularity` invert the usual relationship between AI tools and malware?</summary>

Instead of attacking the LLM through prompts, traditional supply-chain malware on developers' hosts *invoked locally installed AI CLIs (`Claude`, `Gemini`, `Q`)* as reconnaissance and secret-exfiltration assistants (`CVE-2025-10894`, [`B06`](../../06-breach-anatomies/B06-nx-s1ngularity.md)).

</details>

## Further reading

- Postmark Security Notice, [*Information Regarding Malicious postmark-mcp Package*](https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package), Sep 25, 2025
- Pillar Security, [*New Vulnerability in GitHub Copilot and Cursor: How Hackers Can Weaponize Code Agents*](https://www.pillar.security/blog/new-vulnerability-in-github-copilot-and-cursor-how-hackers-can-weaponize-code-agents), Mar 18, 2025
- Palo Alto Networks Unit 42, [*OpenClaw AI Supply Chain Risk*](https://unit42.paloaltonetworks.com/openclaw-ai-supply-chain-risk/), Jun 2026
- AWS Security Bulletin `AWS-2025-015`, [`CVE-2025-8217` — Amazon Q Developer for VS Code](https://aws.amazon.com/security/security-bulletins/AWS-2025-015/), Jul 2025

---
<!-- BEGIN:NAV -->
[⬅ Prev: A15 · Package hallucination (slopsquatting)](../A15-package-hallucination/README.md) · [📚 Part 4](../README.md) · [Next: A17 · Insecure-by-default AI infrastructure ➡](../A17-insecure-default-infrastructure/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
