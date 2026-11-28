<!-- asp:meta id=B17 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Field notes #2 — git argument injection and token leak

> **ASP-B17** · 🟡 201 · Year: 2026 · Evidence: 🟧 Published GHSA (author-reported, fixed) · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [argument injection & canonicalization](../01-security-fundamentals/F13-validation-encoding-canonicalization.md) · [path traversal](../01-security-fundamentals/F14-classic-web-vulns.md) · [scoped secrets](../01-security-fundamentals/F18-crypto-secrets.md)

> [!IMPORTANT]
> **Blameless post-mortem & disclosure note.** This page documents a **published, patched** advisory (`GHSA-m7rc-5c8j-747x`, reported by this primer's author `nagarajulu`, published `2026-11-20`, fixed in `terravision` **`0.56.4`**). Facts follow the published advisory accurately, including what reproduced vs. what did not.

## TL;DR

`GHSA-m7rc-5c8j-747x` (**Low severity**, `patrickchugh/terravision` `<= 0.56.3`, fixed **`0.56.4`**) analyzed `terravision`'s `gitlibs` source-cloning helper when handling crafted Git/Terraform module URLs: **`TF_TOKEN_*` credentials leaked cross-origin (`CWE-200`)** and **`//subfolder` + `..` canonicalization flaws permitted path traversal (`CWE-22`)**. Notably, the maintainer verified that the reported `--upload-pack` argument-injection command-execution vector (`CWE-88`/`CWE-78`) **did not reproduce** under modern `GitPython >= 3.1.60` (`UnsafeOptionError`) — making this a sharp lesson in testing claims honestly and fixing canonicalization & credential scoping.

## Timeline

| Date | Event |
|---|---|
| Nov 2026 | Findings on `terravision` `gitlibs` (`git` argument handling, path traversal, and `TF_TOKEN_*` handling) disclosed responsibly |
| Nov 20, 2026 | Maintainer fixes confirmed issues in **`terravision 0.56.4`** and publishes **`GHSA-m7rc-5c8j-747x`** (rated **Low**) |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Src["🟥 Untrusted IaC / AI Repo Source URL<br/>(//../traversal · attacker host)"]:::untrusted --> GL["⚙️ terravision gitlibs"]:::neutral
    Env["🟪 Environment Token<br/>TF_TOKEN_* Credentials"]:::secret --> GL
    subgraph TB1 ["Trust boundary: repo URL & path parsing"]
        GL -->|"no host match / uncanonicalized subfolder"| Sink["🟥 Outbound Token Header OR<br/>Escaped Local Directory Write"]:::untrusted
    end
    GL -. "--upload-pack option blocked by<br/>GitPython >= 3.1.60 UnsafeOptionError" .- Blocked["🟨 Safe Git Wrapper"]:::control
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

Even when a downstream library (`GitPython >= 3.1.60`) blocks dangerous `--upload-pack` option flags natively, failing to scope environment secrets by destination origin and failing to canonicalize `//subfolder` + `..` segments still leaks tokens and escapes directories.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker / Poisoned IaC Reference
    participant Tool as ⚙️ terravision gitlibs (<= 0.56.3)
    participant Git as 🔧 Git / Local Filesystem
    participant Host as 🟦 External Git Server

    Atk->>Tool: Supplies crafted Terraform module source with attacker host and //../subfolder
    Note over Tool: Attaches TF_TOKEN_* without matching expected registry host
    Tool->>Host: Sends authenticated request carrying TF_TOKEN_* to untrusted host
    Tool->>Git: Resolves uncanonicalized //subfolder/../ target path
    Git-->>Tool: Extracts files outside intended local cache directory
    Note over Git: GitPython >= 3.1.60 raises UnsafeOptionError on --upload-pack (RCE path non-repro)
```

Passing uncanonicalized module URLs into CLI/git helpers leaks host-agnostic environment secrets cross-origin (`CWE-200`) and bypasses naive path containment (`CWE-22`).

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Reads `TF_TOKEN_*` credentials from process environment (`CWE-200`) |
| Exposure to untrusted content | ✅ | Untrusted Infrastructure-as-Code source URLs or LLM-generated repo paths |
| Ability to communicate externally | ✅ | Git client makes outbound HTTP requests carrying leaked tokens to untrusted origins |

## Root cause, in principle terms

1. **Ambient cross-origin credential injection (`F10`, `F18`, `CWE-200`):** Injecting `TF_TOKEN_*` headers based solely on env presence rather than pinning credentials strictly to trusted target origins lets untrusted source URLs steal registry tokens.
2. **Non-canonical path handling (`F13`, `CWE-22`):** Allowing Terraform `//subfolder` syntax combined with `..` sequences prior to `realpath()` + `is_relative_to()` allowed path escape out of target cache folders (`Lab L08`).
3. **Why checking argument-injection defense maturity matters (`F13`, `CWE-88`):** Older git/CLI wrappers were vulnerable to `--upload-pack=` option injection (and Anthropic's git MCP hit an argument-injection write bug in `--output=` via `CVE-2025-68144`); modern `GitPython >= 3.1.60` caught `--upload-pack` via `UnsafeOptionError`, showing why library upgrades + `--` guards complement application checks.

## Vendor fix & disclosure

Maintainer **patrickchugh** confirmed the `TF_TOKEN_*` cross-origin token leak and `//subfolder` + `..` traversal, patched both in **`terravision 0.56.4`**, verified that `--upload-pack` RCE did not reproduce with `GitPython >= 3.1.60`, and published **`GHSA-m7rc-5c8j-747x`** (rated **Low**, `2026-11-20T09:21:09Z`). *(Note: the advisory body mentions `<= 0.56.2` while the structured version range covers `<= 0.56.3`, fixed in `0.56.4`.)*

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    URL["Untrusted Repo Source + Subfolder"] --> Auth["🟨 Origin-Scoped Token Check<br/>(Attach TF_TOKEN_* ONLY to exact matching host)"]:::control
    Auth --> Path["🟨 Canonicalize Subfolder (realpath +<br/>is_relative_to + '--' argv delimiter)"]:::control
    Path -->|"clean path & host-matched auth"| Safe["🟩 Isolated Local Cache"]:::trusted
    linkStyle 1,2 stroke:#1a7f37,stroke-width:3px
```

Scoping `TF_TOKEN_*` exclusively to exact verified registry hostnames and resolving canonical `realpath()` target paths *before* directory access (`0.56.4`) eliminates both cross-origin credential leaks and traversal.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM02:2025` Sensitive Information Disclosure · `LLM06:2025` Excessive Agency |
| OWASP Top 10 for Agentic Applications (2026) | `ASI02` Tool Misuse & Exploitation |
| MITRE ATLAS | `AML.T0049` Software Flaw in AI Tool Ecosystem |
| CWE | `CWE-22` Path Traversal · `CWE-200` Exposure of Sensitive Information · `CWE-78` · `CWE-88` Argument Injection |

## Lessons for builders

1. **Always bind environment tokens strictly to expected target origins (`F18`, `K20`):** Passing ambient `TF_TOKEN_*`, `GITHUB_TOKEN`, or `.netrc` secrets to arbitrary user/AI-supplied URLs leaks credentials on the very first malicious redirect or domain.
2. **Canonicalize `//subfolder` and `..` paths consistently (`F13`, `Lab L08`):** Strip/normalize tool-specific delimiters, resolve `realpath()`, and verify `Path.is_relative_to(cache_root)`.
3. **Verify library security controls empirically & keep severity honest:** Distinguish theoretical flag/RCE chains from reproducible impact, upgrade `GitPython >= 3.1.60`, and explicitly pass `--` end-of-options markers before git refs (`CVE-2025-68144`).

## Sources

- [GitHub Security Advisory `GHSA-m7rc-5c8j-747x` (`patrickchugh/terravision`, published Nov 20, 2026)](https://github.com/patrickchugh/terravision/security/advisories/GHSA-m7rc-5c8j-747x)
- [A09 · Classic bugs inside AI tools & MCP servers](../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) · [F13 · Validation & canonicalization](../01-security-fundamentals/F13-validation-encoding-canonicalization.md) · [Lab L08 · Path traversal](../labs/L08-path-traversal/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B16 · Field notes #1 — SSRF and middleware bypass in a Jupyter MCP server](B16-field-notes-jupyter-mcp.md) · [📚 Part 6](README.md) · [Next: B18 · Second-order injection between enterprise agents ➡](B18-second-order-inter-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
