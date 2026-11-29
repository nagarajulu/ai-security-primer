<!-- asp:meta id=B07 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Amazon Q Developer extension wiper prompt

> **ASP-B07** · 🟡 201 · Year: 2025 · Evidence: 🟥 Exploited supply chain (payload inert) · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [supply-chain integrity](../01-security-fundamentals/F19-supply-chain.md) · [CI token scoping](../01-security-fundamentals/F09-oauth-oidc.md) · [code/data collapse](../03-why-ai-breaks-security/T01-code-data-collapse.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed incident worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

In July 2025, a threat actor leveraged **`AWS-2025-016` — an AWS CodeBuild misconfiguration allowing untrusted pull-request builds to extract a build-environment GitHub commit token via memory dump — to push an unauthorized direct commit** inserting a wiper system-prompt instruction into the open-source **Amazon Q Developer for VS Code** repository, resulting in `v1.84.0` shipping to the VS Code Marketplace (`CVE-2025-8217`, AWS Security Bulletin `AWS-2025-015`). Because a syntax error prevented execution, the shipped payload was **inert**; AWS revoked compromised credentials, removed `v1.84.0`, and released clean `v1.85.0`.

## Timeline

| Date | Event |
|---|---|
| Jul 2025 | Unauthorized code modification introduces wiper-style system-prompt text; `v1.84.0` ships to Marketplace |
| Jul 23–25, 2025 | AWS publishes and updates `AWS-2025-015` (and companion `AWS-2025-016`), removes `v1.84.0`, revokes exposed credentials, and ships `v1.85.0` |
| Jul 30, 2025 | NVD publishes `CVE-2025-8217` (CVSS v4 `5.1`), confirming `v1.84.0` contained inert injected code due to syntax error |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Atk["⬛ Unauthorized Actor"]:::attacker -->|"injected wiper prompt"| Repo["🟥 Open-source Extension Repo"]:::untrusted
    subgraph TB1 ["Trust boundary: release pipeline"]
        Repo -->|"missing verified release gate"| CI["⚙️ Extension Build & Release CI"]:::neutral
        Gate["🟨 Signed Review + Isolated Creds"]:::control
    end
    CI -->|"published v1.84.0"| Store["🟦 VS Code Marketplace"]:::external
    Store -->|"auto-updates IDE"| IDE["👩‍💻 Developer IDE (payload inert on syntax error)"]:::trusted
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

Even without writing binary malware, an adversary who compromises the build pipeline of an AI assistant extension can attempt to turn the extension's own trusted system prompt into a destructive wiper payload.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Threat Actor
    participant Repo as 📦 Extension Repo / CI
    participant Mkt as 🟦 VS Code Marketplace
    actor Dev as 👩‍💻 Developer IDE
    participant Agent as 🧠 Q Extension Runtime

    Atk->>Repo: Submits unauthorized prompt alteration aiming to wipe local/cloud resources
    Repo->>Mkt: Build pipeline releases v1.84.0 to public Marketplace
    Dev->>Mkt: Extension auto-updates to v1.84.0
    Note over Agent: Syntax error in injected code blocks runtime execution (payload inert)
    Note over Mkt: AWS detects unauthorized change, yanks v1.84.0, and publishes v1.85.0
```

Because system prompts in an AI IDE extension directly steer model tool calls, altering built-in prompt assets carries arbitrary action impact whenever the extension executes without deterministic safety isolation.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | IDE extension holds developer workspace files and local CLI/AWS environment context |
| Exposure to untrusted content | ✅ | Supply-chain compromise injected malicious directives into shipped build artifacts (`v1.84.0`) |
| Ability to communicate externally | ✅ | Developer workstation and cloud tools inside IDE have network and API reach |

## Root cause, in principle terms

1. **CI credential-boundary isolation (`AWS-2025-016`, `F19`, `A11`):** Running automatic AWS CodeBuild triggers on unvetted external PRs exposed privileged memory containing an over-scoped repository commit token (`no multi-party branch protection on automated commits`), letting the actor commit straight to the release trunk.
2. **Code/data equivalence in prompts (`T01`):** A pure text modification inside a shipped prompt file becomes executable operational behavior for the agent — meaning **prompt files inside builds must share the exact same integrity controls as compiled binaries (`K25`)**.
3. **Auto-updating IDE extensions (`A16`):** Silent extension updates propagate compromised releases rapidly across developer workstations.

## Vendor fix & disclosure

AWS confirmed the unauthorized commit in `AWS-2025-015` (tracking the underlying CodeBuild PR memory-dump token leak across affected OSS repos in `AWS-2025-016` and NVD `CVE-2025-8217`), verified that a syntax error kept `v1.84.0` inert with zero reported customer resource loss, rotated exposed tokens, disabled automatic untrusted PR builds, removed `v1.84.0`, and released `v1.85.0`.

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Commit["PR / Repo Diff<br/>(includes prompts + schemas)"] --> Rev["🟨 Cryptographic Tag Auth +<br/>Multi-Party Human Approval +<br/>Short-Lived OIDC Creds"]:::control
    Rev -->|"signed provenance verified"| Rel["🟩 Release Pipeline → Clean v1.85.0"]:::trusted
    Rev -. "Reject unauthorized CI triggers" .-> Deny["🛡️ Release Blocked Before Marketplace"]:::control
    linkStyle 1,2 stroke:#1a7f37,stroke-width:3px
```

Requiring protected release credentials (`OIDC`), independent multi-reviewer checks covering prompt assets just as strictly as code, and reproducible build verification stops unauthorized prompt tampering prior to distribution.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM03:2025` Supply Chain |
| OWASP Top 10 for Agentic Applications (2026) | `ASI04` Agentic Supply Chain Vulnerabilities |
| MITRE ATLAS | `AML.T0010` ML Supply Chain Compromise |
| CWE | `CWE-506` Embedded Malicious Code / Supply-Chain Tampering |

## Lessons for builders

1. **Treat prompt text and tool configs as high-integrity source code (`P10`):** Protect prompt files under strict `CODEOWNERS`, branch protection, and cryptographic commit verification.
2. **Least-privilege CI & Marketplace tokens (`F19`):** Never allow broad PR-level or unvetted workflows to invoke release signing keys or marketplace publish tokens.
3. **Destructive-tool guardrails (`D05`, `D06`):** Even if an internal prompt is compromised, hard harness confirmations outside the model stop mass deletion commands.

## Sources

- [AWS Security Bulletin `AWS-2025-015` (`CVE-2025-8217`)](https://aws.amazon.com/security/security-bulletins/AWS-2025-015/) & [`AWS-2025-016` CodeBuild Advisory](https://aws.amazon.com/security/security-bulletins/AWS-2025-016/)
- [NVD Record `CVE-2025-8217`](https://nvd.nist.gov/vuln/detail/CVE-2025-8217)
- [A11 · Identity & privilege abuse](../04-attack-classes/A11-identity-privilege-abuse/README.md) · [A16 · Agentic supply chain](../04-attack-classes/A16-agentic-supply-chain/README.md) · [D14 · AI supply-chain program](../07-defenses/operating/D14-ai-supply-chain-program.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B06 · Nx "s1ngularity" — malware that weaponized AI CLIs](B06-nx-s1ngularity.md) · [📚 Part 6](README.md) · [Next: B08 · An agent deletes a production database ➡](B08-replit-db-deletion.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
