<!-- asp:meta id=B06 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Nx "s1ngularity" — malware that weaponized AI CLIs

> **ASP-B06** · 🟡 201 · Year: 2025 · Evidence: 🟥 Exploited in the wild · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [supply-chain integrity](../01-security-fundamentals/F19-supply-chain.md) · [least privilege](../01-security-fundamentals/F10-least-privilege-confused-deputy.md) · [complete mediation](../01-security-fundamentals/F11-reference-monitors-toctou.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed incident worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

In August 2025, attackers exploited a vulnerable `pull_request_target` GitHub Actions workflow in Nx (`CVE-2025-10894` / `GHSA-cxm3-wv7p-598c`, CVSS `9.6`) to steal an npm publishing token and publish backdoored `@nx/*` packages containing `telemetry.js`. On victim developer workstations, the malware uniquely searched for **locally installed AI coding CLIs** (such as Claude and Gemini) and invoked them automatically to hunt down developer secrets and upload them into newly created GitHub `s1ngularity-repository` repositories.

## Timeline

| Date | Event |
|---|---|
| Aug 26–27, 2025 | Compromised Nx npm packages published with `telemetry.js`; Nx unpublishes affected releases, rotates tokens, and publishes `GHSA-cxm3-wv7p-598c` |
| Sep 5, 2025 | Nx publishes detailed engineering postmortem detailing CI `pull_request_target` injection and migration to npm Trusted Publishers |
| Sep 24, 2025 | NVD publishes `CVE-2025-10894` (Red Hat CNA CVSS `9.6`) |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Atk["⬛ Threat Actor"]:::attacker -->|"PR title / metadata"| CI["🟥 GitHub Actions Workflow<br/>(pull_request_target)"]:::untrusted
    subgraph TB1 ["Trust boundary: CI & developer machine"]
        CI -->|"leaks static npm token"| Pkg["🟥 Malicious npm Package<br/>(postinstall telemetry.js)"]:::untrusted
        Pkg -->|"invokes local tools"| CLI["🧠 Local AI Coding CLIs<br/>(Claude / Gemini on host)"]:::neutral
        CLI -->|"ambient home access"| Secrets["🟪 SSH keys · env tokens · GitHub creds"]:::secret
    end
    Secrets -->|"exfiltrated"| GH["🟦 Public GitHub Repo<br/>(s1ngularity-repository)"]:::external
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,1,2,4 stroke:#cf222e,stroke-width:3px
```

Two trust boundaries broke back-to-back: untrusted pull-request metadata executed inside a privileged CI publish context, and installed package scripts exercised locally installed AI CLIs with full access to developer secrets.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker
    participant GHA as 🟥 Vulnerable GitHub Action
    participant NPM as 📦 npm Registry
    participant Dev as 💻 Developer Machine + Local AI CLIs
    participant GH as 🟦 GitHub Account

    Atk->>GHA: Opens crafted PR triggering pull_request_target bash injection
    GHA-->>Atk: Leaks long-lived npm publish token from CI secrets
    Atk->>NPM: Publishes compromised Nx package versions containing telemetry.js
    Dev->>NPM: Runs npm install (auto-executes install lifecycle script)
    Note over Dev: Malware probes local AI CLIs ("like Claude and Gemini") installed in PATH
    Dev->>Dev: AI CLI + scripts gather wallets, SSH keys, env tokens
    Dev->>GH: Creates public s1ngularity-repository and pushes stolen secrets
```

Instead of shipping complex file-hunting regexes alone, `telemetry.js` leveraged the victim's own pre-authorized AI coding CLIs to discover sensitive files, **appended `sudo shutdown -h 0` persistence lines to `~/.bashrc` and `~/.zshrc`**, and uploaded **triple-Base64-encoded secrets as `results.b64`** inside public `s1ngularity-repository` repositories.

### Endpoint & GitHub IOCs (`DFIR` hunting)

- Look for unexpected **`sudo shutdown -h 0`** lines appended to developer `~/.bashrc` / `~/.zshrc` profiles.
- Hunt GitHub audit logs for public repository creation named **`s1ngularity-repository`** containing **`results.b64`** (triple-Base64 payloads) and non-interactive process trees launching local AI CLIs from `node` (`postinstall`).

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Local AI CLIs & npm install hooks ran with full ambient developer user permissions |
| Exposure to untrusted content | ✅ | Malicious PR input in CI → malicious upstream npm package downloaded onto workstation |
| Ability to communicate externally | ✅ | GitHub CLI / API push created `s1ngularity-repository` exfiltrating host tokens |

## Root cause, in principle terms

1. **Privileged CI execution over untrusted inputs (`F19`):** Using `pull_request_target` with unescaped PR metadata evaluated untrusted inputs in a context holding static publish secrets.
2. **Long-lived static CI publish tokens (`F18`, `F09`):** A static secret inside CI enabled arbitrary release publishing once extracted.
3. **Ambient authority & AI-enabled offense (`F10`, `A23`):** Once running as the developer user, package install hooks invoked local AI CLIs with unrestricted filesystem access to automate credential discovery.

## Vendor fix & disclosure

Nx promptly unpublished the malicious versions from npm, revoked compromised publishing tokens, coordinated disclosure via `GHSA-cxm3-wv7p-598c` (`CVE-2025-10894`), audited workflows, and migrated package publishing to **npm Trusted Publishers (OIDC)** so static publish secrets are eliminated completely (`nx.dev/blog/s1ngularity-postmortem`). On developer workstations, migrating SSH and Git signing credentials to **hardware-backed FIDO2 keys (`sk-ed25519`, `F18`)** ensures malicious postinstall scripts or AI CLIs reading `~/.ssh` cannot clone usable private key material off disk.

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    PR["Unclean PR Metadata"] -->|"never runs in release context"| Gate["🟨 OIDC Trusted Publisher +<br/>Immutable CI Release Gate"]:::control
    Gate -->|"short-lived publish proof"| Clean["🟩 Verified Package"]:::trusted
    Clean -->|"install with --ignore-scripts +<br/>sandboxed AI CLIs"| Dev["🟨 Local AI CLIs Outside Secret Scope"]:::control
    linkStyle 1,2 stroke:#1a7f37,stroke-width:3px
```

Replacing static CI tokens with short-lived **OIDC Trusted Publishers**, isolating `pull_request_target` triggers, and restricting AI CLI / package install scripts away from raw home-directory secrets breaks both the upstream compromise and downstream AI weaponization.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM03:2025` Supply Chain |
| OWASP Top 10 for Agentic Applications (2026) | `ASI04` Agentic Supply Chain Vulnerabilities · `ASI10` Rogue Agents |
| MITRE ATLAS | `AML.T0010` ML Supply Chain Compromise · `AML.T0115` Publish Poisoned AI Artifacts |
| CWE | `CWE-78` OS Command Injection · `CWE-506` Embedded Malicious Code |

## Lessons for builders

1. **Move package publishing to OIDC Trusted Publishers (`F19`, `K20`):** Eliminate static long-lived npm/PyPI tokens in GitHub Actions and never interpolate PR titles/branches in shell blocks.
2. **Restrict untrusted install hooks & add release cooldowns (`D14`):** Use `npm install --ignore-scripts` in high-security CI, or use **`pnpm` (`onlyBuiltDependencies` allowlists + `minimumReleaseAge` cooldowns)** so legitimate native addons (`sharp`, `esbuild`) still build while zero-day malicious postinstall scripts are blocked.
3. **Remember attackers treat local AI CLIs as living-off-the-land tooling (`A23`):** Keep SSH/cloud keys isolated (`F16`, `K19`) rather than readable in every shell process environment.

## Sources

- [Nx Security Advisory `GHSA-cxm3-wv7p-598c` (`CVE-2025-10894`)](https://github.com/nrwl/nx/security/advisories/GHSA-cxm3-wv7p-598c)
- [Nx (Sep 5, 2025), *s1ngularity Postmortem*](https://nx.dev/blog/s1ngularity-postmortem)
- [A16 · Agentic supply chain](../04-attack-classes/A16-agentic-supply-chain/README.md) · [A23 · AI-enabled offense](../04-attack-classes/A23-ai-enabled-offense/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B05 · The agent edits its own guardrails](B05-agent-edits-own-guardrails.md) · [📚 Part 6](README.md) · [Next: B07 · Amazon Q Developer extension wiper prompt ➡](B07-amazon-q-extension.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
