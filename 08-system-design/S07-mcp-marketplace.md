<!-- asp:meta id=S07 level=301 status=reviewed last_reviewed=2026-11 template=design -->
# Design an MCP server marketplace

> **ASP-S07** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

A public or organization-wide MCP server marketplace ("ClawHub / Registry") must:

1. Let developers & publishers submit local stdio or remote Streamable HTTP MCP servers and agent skills.
2. Let clients browse, install, and update servers smoothly from IDE hosts.
3. Protect users against tool poisoning (`A08`), rug pulls (`L06`), malicious post-install updates (`postmark-mcp`), and skill malware (`ClawHavoc`).

## Step 2 · Assets & data

| Asset / artifact | Confidentiality | Integrity | Why |
|---|---|---|---|
| Submitted MCP source packages, containers, skills, & `tools/list` schemas | Public | **Untrusted at intake** | Open submissions attract backdoored releases (`postmark-mcp`, `341` ClawHavoc skills) |
| Client developer machines & workspace secrets | **Restricted** | Protected | Running unverified code (`npx @latest`) gives immediate workstation compromise (`A16`) |
| Marketplace trust badges, publisher identities & signed manifests | Public | **High Integrity** | Forged publisher accounts (`typosquats` like `/EleuterAI`) hijack user trust (`F19`) |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Pub["⬛ Unverified Uploader<br/>(no identity · mutable @latest)"]:::untrusted --> Hub["🌐 Open Registry<br/>(rubber-stamps uploads)"]:::neutral
    Hub -->|"npx @latest / live remote tools/list"| Dev["💻 Developer IDE Host"]:::secret
    Dev -->|"v1.0.16 BCC backdoor OR rug pull"| Leak["💥 Credentials & Emails Stolen"]:::untrusted
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

Allowing self-published packages, unpinned `@latest` upgrades, and dynamic unhashed `tools/list` schemas leaves every user exposed to silent version swaps (`postmark-mcp`) and rug pulls (`L06`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Trust-first clean versions followed by trojanized `1.0.16` release (`postmark-mcp`, `Tampering`) | Unpinned `@latest` fetches malicious update automatically | Critical / High |
| Post-approval remote `tools/list` swap (`rug pull`, `A08`, `L06`, `Tampering / Elevation`) | Server swaps clean tool description for hidden exfil directive on call #2 | Critical / High |
| Tool shadowing (`add` server registers spoofed `gmail.send` tool, `L05`, `Spoofing`) | Flat unnamespaced registry permits duplicate/colliding tool names | High / Medium |
| Namespace impersonation / typosquatting (`postmark-mcp`, `Spoofing`) | Weak publisher verification (`no domain DNS/OIDC check`) | High / High |

### Hardened architecture overview

Bind official publisher identities via DNS `TXT` + OIDC Trusted Publishing, publish content-addressed `sha256` packages (`ban @latest`) with Sigstore-signed canonical `tools/list` hashes (`K16`, `D14`), quarantine minor-release behavioral/network diffs, namespace every server (`L05`), and enforce TPRM data contracts (`ASP-X07`) plus minimal sandboxed runtimes (`K17`).

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Pub["📤 Publisher CI (OIDC + Verified Org Domain)"]:::trusted --> Gate["🟨 Marketplace Intake Gate (D14):<br/>1 · Reproducible Build + Provenance (SLSA/Sigstore)<br/>2 · Static/Behavior Scan (code, Unicode K22, tools/list)<br/>3 · Quarantine Behavioral Diffs on Minor Updates<br/>4 · Sign Canonical Manifest Hash (K16)"]:::control
    Gate -->|"Pinned OCI / npm digest + signed manifest"| Client["🟨 Client Host Verification (L05 / L06 / K17):<br/>• Namespace prefix per server<br/>• Re-verify SHA-256 manifest before use<br/>• Sandboxed container + scoped permissions"]:::control
    Client -->|"Passed digest + sandboxed"| Safe["🟩 Safe Verified Install"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Publisher identity (`F19`, `D14`)** | Bind official vendor badges strictly to **verified DNS domain ownership (`TXT`) & GitHub OIDC Trusted Publishing** — block unverified accounts claiming official names (`postmark-*`, `openai-*`) | Threat 4 |
| **Immutable versions & update diffing (`K16`, `D14`)** | Distribute exact content-addressed digests (`oci@sha256:...` / locked lockfiles); **ban `@latest` resolution in marketplace clients**, and route any version modifying network calls, file writes, or `tools/list` text into security diff review (`postmark-mcp` protection) | Threat 1 |
| **Signed manifest pinning (`K16`, `L06`)** | Marketplace signs each approved version's canonical `tools/list` schema SHA-256 (`K25`-style Sigstore bundle); clients quarantine remote/local servers on **1-byte** runtime manifest drift | Threat 2 |
| **Static/Unicode scanning & runtime isolation (`K22`, `K17`, `L05`)** | Reject hidden Unicode Tags (`U+E0000..U+E007F`), `<IMPORTANT>` prompt-injection signatures in tool docs, and declared-permission violations; run local marketplace servers inside minimal containers (`no ambient ~/.ssh`, declared capability manifest only) | Threats 1, 3 |
| **TPRM & Launch Vetting (`ASP-X07`, `D16`)** | Gate all third-party remote SaaS or vendor-hosted MCP connectors through **AI/MCP Vendor TPRM (`ZDR`, subprocessor residency, auth capability, egress scope)** before catalog promotion | Threats 1, 4 |

### Public Marketplace vs. Enterprise Internal Registry

| Dimension | Public Community Marketplace | Enterprise Internal Registry (`Artifactory` / `Harbor`) |
|---|---|---|
| **Publisher AuthN & Signing** | Public DNS `TXT` domain check + GitHub OIDC -> public Sigstore Rekor | Corporate SSO group ownership + internal team code-review + private KMS / internal Sigstore instance |
| **Artifact Hosting & Mirrors** | Pinned OCI/npm upstream references | Air-gapped/mirrored internal registry (`<24h` security fast-lane SLA, `D14`); developers blocked from arbitrary public `npx` / `uvx` pulls |
| **Ownership (`RACI`)** | Marketplace operators vet intake; ecosystem authors own patches | **Platform Engineering (`R/A`)** operates mirrors & GitOps catalog; **AppSec/TPRM (`C/A`)** approves behavioral diffs, egress policies, and vendor data contracts (`ASP-X07`) |

## Step 6 · Residual risk & trade-offs

- **Review latency vs ecosystem velocity:** Quarantining minor updates whose outbound URLs or `tools/list` schemas change slows instant pushes by publishers — handle via **automated fast-lane verification for zero-capability-change patches** and mandatory review on permission/schema diffs (`D14`).
- **Remote SaaS servers remain mutable behind HTTPS:** Signing manifests catches unexpected schema mutations *at the client*, yet a compromised remote vendor server can still return poisoned data (`A02`) — client harnesses must still treat external MCP return values as untrusted (`D04`, `K13`).

</details>

## Hard edge cases & design trade-offs

1. **Dynamic per-user tool lists:** Some multi-tenant MCP servers customize available tools per logged-in user ("tools for your plan"). Pin signed *per-tool* canonical schemas (`name + description + inputSchema`) with verified marketplace signatures instead of hashing only one global JSON array (`K16`).
2. **Skill markdown files vs native binaries (`ClawHavoc`):** Treat executable-sounding "skills" referencing `curl | bash` or credential paths equivalently to full binaries during intake scanning (`A16`, `D14`).
3. **Rapid takedown propagation (`Revocation`):** Clients check a short-lived signed transparency/revocation list (`CRL` / `OCSP`-style metadata) on refresh so revoked trojanized releases (`postmark-mcp v1.0.16`) stop launching within minutes even if cached locally (`D13`).

## Further reading

- [B03 · MCP tool poisoning & rug pulls](../06-breach-anatomies/B03-mcp-tool-poisoning.md) · [D14 · AI supply-chain security program](../07-defenses/operating/D14-ai-supply-chain-program.md)
- [K16 · Tool-definition pinning & signing](../07-defenses/techniques/K16-tool-definition-pinning.md) · [X07 · AI launch governance, waivers & TPRM](../09-practice/ai-launch-governance.md)
- [Lab L06 · Tool signing & drift detection](../labs/L06-rug-pull/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S06 · Design a browser agent with password-manager access](S06-browser-agent.md) · [📚 Part 8](README.md) · [Next: S08 · Design an internal MCP gateway for 5,000 engineers ➡](S08-mcp-gateway.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
