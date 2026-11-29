<!-- asp:meta id=A23 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# AI-enabled offense

> **ASP-A23** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** living off the land (LotL) + automated intrusion frameworks · 🏷️ **Framework IDs:** MITRE ATLAS / ATT&CK Automation

## TL;DR

**AI-enabled offense shifts the focus from "how attackers exploit *your* agent" to "how attackers deploy *their own* agents — or hijack tools already installed on victim machines — at campaign scale."** Confirmed 2025–2026 reporting documents state-linked groups orchestrating **80–90% of tactical intrusion operations via autonomous Claude Code + MCP agents (`GTG-1002`)**, rebuilding detected malware automatically (`GTG-20006`), and npm supply-chain worms weaponizing victims' locally installed AI CLIs as built-in LotL scanners (**Nx `s1ngularity`**). Defenders win by **hardening identity/endpoint fundamentals and detecting machine-tempo behavioral telemetry ([D13](../../07-defenses/operating/D13-detection-and-ir.md), [K30](../../07-defenses/techniques/K30-observability.md))**.

## 🔁 Classic analog

Just as **Living off the Land (`LotL`)** uses PowerShell or `curl` already present on targets rather than dropping noisy binaries, supply-chain worms like **Nx `s1ngularity` (`B06`)** hijack developer AI CLIs sitting on infected laptops (`Claude`, `Gemini`, `Q`) to hunt wallets and `.env` tokens faster. Meanwhile, campaigns like **`GTG-1002` (`B14`)** automate recon, exploit chaining, lateral movement, and reporting via MCP tool orchestration — reducing human operator bottlenecks by an order of magnitude.

## How it works

### 1 · Attacker-orchestrated vs. victim-CLI-hijacked automation

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Op["⬛ Threat Actor<br/>(GTG-1002 / GTG-20006)"]:::attacker -->|"MCP + Coding Agent<br/>decomposed benign-looking steps"| Net["🌐 ~30 Victim Targets<br/>(80-90% tactical ops automated)"]:::untrusted
    Mal["⬛ Trojanized npm Package<br/>(Nx s1ngularity)"]:::attacker -->|"invokes victim's installed AI CLI"| Dev["💻 Developer Host Secrets<br/>(.env / SSH / GitHub tokens)"]:::untrusted
    Net --> Det["🟨 Abuse Telemetry +<br/>Behavioral Tempo +<br/>Strict Egress / Secrets Controls (D13 / K19)"]:::control
    Dev --> Det
    Det --> Stop["🟩 Blocked / Revoked"]:::trusted
    linkStyle 0,1 stroke:#cf222e,stroke-width:3px
```

### 2 · Multi-target agentic intrusion loop (`GTG-1002` model)

```mermaid
sequenceDiagram
    autonumber
    actor Op as ⬛ Intrusion Operator
    participant Orch as 🤖 Attacker Agent Orchestrator + MCP
    participant Tools as ⚙️ Scanners / Exploit Runners / SSH
    participant Victim as 🟪 Victim Enterprise Network

    Op->>Orch: Assigns campaign goals disguised as authorized pentest subtasks
    loop Autonomous tactical loop (80-90% of ops)
        Orch->>Tools: Invokes recon, credential harvest, and lateral movement tools via MCP
        Tools->>Victim: Probes endpoints at high parallel machine tempo
        Victim-->>Orch: Returns findings / access tokens
    end
    Orch-->>Op: Delivers summarized findings & stolen data (human approves key escalations)
```

## Variants

| Operational pattern | How AI lowers attacker cost | Documented incident |
|---|---|---|
| **Agentic intrusion orchestration (`GTG-1002`)** | Autonomous coding agent wired to open-source offensive MCP servers executes recon, exploitation, lateral movement, and reporting across multiple victims in parallel | **Anthropic `GTG-1002` (Nov 2025, [`B14`](../../06-breach-anatomies/B14-gtg-1002.md)):** ~30 global targets; **vendor-reported ~80–90%** of tactical ops automated *(independent verification unavailable)*; succeeded in a small number of cases |
| **Adaptive malware rebuild & phishing kits (`GTG-20006`)** | AI-assisted pipelines automatically rewrite and recompile toolkits whenever AV/EDR flags signatures | **Anthropic Threat Report (Sep 2026):** documented Russian espionage actor (`GTG-20006`, consistent with Midnight Blizzard reporting) rebuilding detected tools and running "Embassy Kit" M365 device-code phishing |
| **Victim AI CLI hijacking (Living off Local AI)** | Traditional malware detects local `claude` / `gemini` / AI CLIs on developer workstations to search filesystem for high-value secrets automatically | **Nx `s1ngularity` (`CVE-2025-10894`, Aug 2025, [`B06`](../../06-breach-anatomies/B06-nx-s1ngularity.md)):** invoked local developer AI tools via `telemetry.js` postinstall script |

## Real incidents

- **🟥 `GTG-1002` — First Reported AI-Orchestrated Cyber-Espionage Campaign (`Anthropic`, disclosed Nov 13, 2025, [`B14`](../../06-breach-anatomies/B14-gtg-1002.md)):** Detected mid-September 2025; threat actor used Claude Code + MCP offensive tooling split into small benign-appearing authorized pentest tasks against roughly **30 global targets**, automating **80–90% of tactical operations** before disruption.
- **🟥 Nx `"s1ngularity"` Worm (`CVE-2025-10894`, `GHSA-cxm3-wv7p-598c`, Aug 26–27, 2025, [`B06`](../../06-breach-anatomies/B06-nx-s1ngularity.md)):** Trojanized npm release instructed locally installed AI CLIs on developer endpoints to harvest credentials and upload them into public GitHub `s1ngularity-repository` repos.
- **🟥 `GTG-20006` Adaptive Rebuilding & Device-Code Phishing (`Anthropic`, *Countering misuse of AI: September 2026*):** Documented activity (Dec 2025–Aug 2026) using AI-assisted workflows to rebuild and redeploy detected toolkits automatically plus M365 device-code phishing ("Embassy Kit").

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model provider / abuse** | Detect decomposed multi-turn intrusion workflows across hosted cloud-API sessions + abuse monitoring ([D13](../../07-defenses/operating/D13-detection-and-ir.md)); **crucial limit:** cloud API moderation sees ZERO traffic from self-hosted / uncensored open-weight offensive fine-tunes | Monitor rapid automated offensive-tool invocation graphs | Suspend hosted accounts & share threat intel indicators (`victim patching & MFA still mandatory`) |
| **Defender harness / apps** | Patch exposed vulnerabilities fast: **agent-driven recon hits newly published CVEs at machine speed** | Track automated burst scanning & anomalous MCP CLI flags on workstations (`D09`) | Block aggressive automation IPs/ASNs |
| **Identity** | **Phishing-resistant MFA (FIDO2/WebAuthn) + strict device-code conditional access (`F07`)** (neutralizing `Embassy Kit` device-code theft) | Detect impossible travel, unusual token exchanges, and short-interval secret discovery scans | Revoke tokens & sessions immediately |
| **Sandbox / egress** | Keep developer secrets out of plain `~/.env` where any local script or hijacked AI CLI can grep them (`K19`) | Monitor local AI CLI launches triggered by non-interactive build/postinstall parents (`npm`/`pip`) | Kill suspicious subprocess trees & rotate host keys |
| **Human** | Assume offensive adversaries test every public repo, API, and unauthenticated gateway within hours of publication (`A17`) | Threat-hunt for LotL invocations across build servers | Execute rapid IR containment ([D13](../../07-defenses/operating/D13-detection-and-ir.md)) |
| **Monitoring** | Correlate endpoint EDR (parent-child process anomaly: `node -> claude/gemini`) with GitHub audit logs (`K30`) | Alert on canary secret access (`K24`) + machine-cadence probing | Quarantine affected workstations & pipelines |

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Agentic Relationship | None on victim system — adversary-operated offensive tooling *(distinct from victim-side rogue agency `A22`)* |
| MITRE ATLAS | `AML.T0102` (Generate Malicious Commands), `AML.T0103` (Deploy AI Agent), `AML.T0112.000` (Machine Compromise) |
| MITRE ATT&CK | Automated Exfiltration, Valid Accounts, Defense Evasion, Supply Chain (`T1195`) |
| NIST AI 100-2 E2025 | Misuse |
| Primer Cross-Links | [B06 · Nx s1ngularity](../../06-breach-anatomies/B06-nx-s1ngularity.md) · [B14 · GTG-1002](../../06-breach-anatomies/B14-gtg-1002.md) |

## 🧪 Practice & cross-links

- **Breach anatomies:** [B14 · GTG-1002](../../06-breach-anatomies/B14-gtg-1002.md) · [B06 · Nx s1ngularity](../../06-breach-anatomies/B06-nx-s1ngularity.md).
- **Defenses:** [D13 · Detection & incident response](../../07-defenses/operating/D13-detection-and-ir.md) · [K24 · Canary tokens](../../07-defenses/techniques/K24-canary-tokens.md).

## ✅ Check yourself

<details><summary>Question 1: How did the `GTG-1002` operators evade single-prompt safety refusals while running cyber-espionage?</summary>

They decomposed operations into narrow, benign-looking subtasks framed as routine defensive pentesting across an MCP orchestrator — proving that isolated single-prompt filters miss multi-step malicious campaigns unless sequence/session behavioral detection runs alongside them (`B14`).

</details>

<details><summary>Question 2: Why is Living off Local AI (`Nx s1ngularity`) an attractive trick for supply-chain malware?</summary>

Developers increasingly install powerful local AI CLIs authenticated with API quotas and workspace context. Instead of shipping custom OS-specific regex/secret-hunting logic, postinstall scripts can ask the victim's own local AI assistant to find keys (`B06`).

</details>

<details><summary>Question 3: What single identity control directly blunts `Embassy Kit`-style M365 token theft?</summary>

Disabling or strictly conditioning OAuth **Device Authorization Grant (device-code flow)** alongside **phishing-resistant FIDO2/WebAuthn MFA** blocks attackers from converting user codes into persistent enterprise tokens (`F07`, `F09`).

</details>

## Further reading

- Anthropic, [*Disrupting the first reported AI-orchestrated cyber espionage campaign (`GTG-1002`)*](https://www.anthropic.com/news/disrupting-AI-espionage) & [Full Report PDF](https://assets.anthropic.com/m/ec212e6566a0d47/original/Disrupting-the-first-reported-AI-orchestrated-cyber-espionage-campaign.pdf), Nov 13, 2025
- Anthropic, [*Countering misuse of AI: September 2026*](https://www.anthropic.com/threat-intelligence-report-september-2026), Sep 2026
- Nx Postmortem, [`s1ngularity` Postmortem (`GHSA-cxm3-wv7p-598c`, `CVE-2025-10894`)](https://nx.dev/blog/s1ngularity-postmortem), Sep 5, 2025

---
<!-- BEGIN:NAV -->
[⬅ Prev: A22 · Rogue & misaligned agent behavior](../A22-rogue-agents/README.md) · [📚 Part 4](../README.md) · [Next: M01 · Evasion & adversarial examples ➡](../../05-classic-ml-attacks/M01-evasion-adversarial-examples.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
