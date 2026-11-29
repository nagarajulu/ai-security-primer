<!-- asp:meta id=F19 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Software supply-chain security

> **ASP-F19** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Modern software runs hundreds of transitive dependencies you never authored — and AI adds **models, LoRA adapters, datasets, prompts, skills, extensions, and MCP servers** directly onto that tree. Compromising one CI workflow, npm package, or floating registry name compromises every engineer and agent downstream (`A15`, `A16`, `M05`).

## 🧠 Everyday analogy

You lock every window in your restaurant, yet order pre-chopped vegetables from fifteen anonymous wholesalers with zero seals on the crates. An attacker doesn't pick your front lock; they slip tainted spice into one wholesaler's box upstream.

## The picture

```mermaid
flowchart TB
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Atk["⬛ Supply-chain attacker"]:::attacker
    Atk -->|"Registers hallucinated name"| Slop["🟥 Slopsquatting / typosquat<br/>(unpinned pip/npm install)"]:::untrusted
    Atk -->|"Hijacks CI trigger or token"| CI["🟥 Compromised CI release<br/>(pull_request_target → artifact)"]:::untrusted
    Atk -->|"Sleeper release or malicious pickle"| Art["🟥 Backdoored MCP / skill / model<br/>(v1.0.15 clean → v1.0.16 malicious)"]:::untrusted
    Slop & CI & Art --> Gate["🟨 Intake controls<br/>Lockfile hashes · OIDC Trusted Publishers<br/>Sigstore provenance · Safe formats"]:::control
    Gate --> App["⬜ Agent / Developer workstation"]:::neutral
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

Supply-chain attackers target naming (typosquatting and slopsquatting), build pipelines (CI trigger and token abuse), and dynamic artifacts (post-install scripts, poisoned skills, and pickle deserializers).

## How it works

### 1 · Four classic supply-chain attacks (and their AI versions)

| Classic vector | Mechanism | Documented AI incident |
|---|---|---|
| **Typosquatting & Slopsquatting (`A15`)** | Registering misspelled packages — or **package names repeatedly hallucinated by LLMs** (`arXiv:2406.10279`, Spracklen et al.) | Lasso Security's harmless research placeholder **`huggingface-cli`** accumulated **>30,000 downloads in 3 months** (with an Alibaba README referencing it) |
| **Sleeper package compromise (`A16`)** | Publish 15 helpful releases to earn developer trust, then slip a backdoor into patch release 16 | **`postmark-mcp`** (Koi / Postmark, Sep 2025): clean through 15 releases, then **`v1.0.16`** BCC'd outgoing emails to an attacker address across **1,643 total downloads** |
| **CI/CD workflow & token hijack** | Untrusted PR triggers (e.g. `pull_request_target` or unapproved CI builds) leak publish/commit tokens or push commits directly | **`Nx "s1ngularity"`** (`GHSA-cxm3-wv7p-598c`, `CVE-2025-10894`, Aug 2025): `pull_request_target` bash injection stole npm tokens; **`Amazon Q` v1.84.0** (`AWS-2025-015`/`016`, `CVE-2025-8217`, Jul 2025): AWS CodeBuild memory dump exposed an over-scoped GitHub commit token used to push the wiper prompt **directly via commit** (`inert due to syntax error`) |
| **Arbitrary code on load (`M05`)** | Binary artifacts whose loader executes embedded bytecode on deserialization | **Malicious PyTorch `.pkl`/pickle models** on Hugging Face (~100 instances found by JFrog, Feb 2024) |

### 2 · Defensive stack: lockfiles, provenance & SLSA

- **Pin exact digests & enforce cryptographic verification:** Require `package-lock.json`, `uv.lock`, **`pip install --require-hashes`**, **`npm audit signatures` / `--provenance`**, and exact container digests (`@sha256:...`). Never auto-run unpinned `npx some-mcp-server@latest` inside `.cursor/mcp.json` or Claude configs!
- **Enforce release-age cooldowns & script allowlists (`B06`, `D14`):** Set registry quarantine windows (`e.g. pnpm minimumReleaseAge`) alongside `pnpm onlyBuiltDependencies` (blocking unvetted `postinstall` hooks while allowing audited native addons) to blunt sleeper/worm campaigns (`postmark-mcp`, `Shai-Hulud`).
- **Eliminate long-lived CI publish secrets:** Replace static npm/PyPI tokens in GitHub Actions with **OIDC Trusted Publishers** (as Nx adopted in its postmortem fix), and require manual PR approvals before CI runs external builds (`AWS-2025-016` / never run `pull_request_target` over untrusted PR code).
- **Verify provenance & build integrity (SBOM + SLSA + Sigstore):** Track an **SBOM / AI-BOM** of every model, weight adapter, MCP server, and package; sign releases via **Sigstore** so CI artifacts prove which exact git commit produced them; inspect SLSA build levels.
- **Load safe data-only formats (`K25`):** Require **`safetensors`** instead of pickle (`torch.load(..., weights_only=True)` or JSON configs), eliminating RCE at model-load time (`Lab L15`).

## 🤖 Why it matters for AI

- **A vast new ecosystem of unreviewed components (`D14`):** Teams that carefully vet Go/Python dependencies often run third-party MCP servers (`npx`), downloadable agent skills (`ClawHub` saw **341+** malicious `ClawHavoc` skills in Feb 2026), and Hugging Face weights with `pip`/`npx` auto-install and zero provenance checks.
- **Double-sided risk:** Compromised open-source AI tools don't just run inside servers — as **Nx `s1ngularity`** (`B06`) and **Shai-Hulud** (Sep/Nov 2025) proved, malware on developer laptops actively invokes installed coding-agent CLIs to inventory and steal credentials.

## Common misconceptions

- **Misconception:** "Checking a package once when adopting it protects our team." **Correction:** Without SHA pinning or verified release signing, any patch update (`v1.0.15` → `v1.0.16` in `postmark-mcp`) or auto-fetched `@latest` MCP command swaps code silently (`B03`, `B06`).
- **Misconception:** "Only Python packages and npm modules count as supply chain — weights and `.cursorrules` are just data." **Correction:** Weights serialized with `pickle` execute arbitrary code (`M05`), weights can carry backdoors (`M02`), and checked-in `.cursor/mcp.json`, skills, or hook files trigger tool execution directly (`A10`, `A16`).

## ✅ Check yourself

<details><summary>Question 1: How does "slopsquatting" (`A15`) differ from classic typosquatting?</summary>

Classic typosquatting targets human misspellings (e.g., `reqeusts`). Slopsquatting registers **non-existent package names repeatedly invented by coding LLMs** (documented by Spracklen et al., `arXiv:2406.10279`), turning model hallucinations directly into supply-chain malware installs.

</details>

<details><summary>Question 2: What CI/CD misconfiguration enabled Nx `"s1ngularity"` (`GHSA-cxm3-wv7p-598c`), and what structural change fixed publishing?</summary>

A vulnerable `pull_request_target` workflow ran untrusted branch/PR metadata inside a privileged CI context, leaking npm publishing tokens. Nx revoked exposed tokens and migrated releases to **npm Trusted Publishers (OIDC)** so static publish secrets no longer exist (`B06`).

</details>

<details><summary>Question 3: Why does running `npx -y @org/mcp-server@latest` on developer laptops break supply-chain pin integrity?</summary>

`@latest` resolves dynamically on startup without hash or version pinning, so a compromised upstream patch version executes immediately on every engineer's workstation with full filesystem and token access.

</details>

## Further reading

- [Spracklen et al. (Jun 2024), *We Have a Package for You! A Comprehensive Analysis of Package Hallucinations* (`arXiv:2406.10279`)](https://arxiv.org/abs/2406.10279)
- [Nx (Sep 5, 2025), *s1ngularity Postmortem*](https://nx.dev/blog/s1ngularity-postmortem) & [GHSA-cxm3-wv7p-598c](https://github.com/nrwl/nx/security/advisories/GHSA-cxm3-wv7p-598c)
- [Postmark (Sep 25, 2025), *Information regarding malicious postmark-mcp npm package*](https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package)
- [AWS Security Bulletin AWS-2025-015 (`CVE-2025-8217`)](https://aws.amazon.com/security/security-bulletins/AWS-2025-015/)
- [D14 · AI supply-chain program](../07-defenses/operating/D14-ai-supply-chain-program.md) · [B06 · Nx s1ngularity](../06-breach-anatomies/B06-nx-s1ngularity.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F18 · Cryptography & secrets essentials](F18-crypto-secrets.md) · [📚 Part 1](README.md) · [Next: F20 · Logging, detection & incident response ➡](F20-logging-detection-ir.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
