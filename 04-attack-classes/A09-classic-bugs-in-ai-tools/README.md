<!-- asp:meta id=A09 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Classic bugs inside AI tools & MCP servers

> **ASP-A09** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** CWE Top 25 · 🏷️ **Framework IDs:** LLM05:2025, LLM06:2025, ASI02, ASI05, MCP05, MCP07

## TL;DR

You do not need clever prompt engineering to compromise many AI tools and MCP servers: standard **SSRF, path traversal, symlink escapes, OS command injection, git argument injection, SQL injection, and wildcard CORS** inside the server code itself account for some of the highest-severity AI CVEs. Harden every tool handler just like an untrusted public web API (`F13`, `F14`, [K15](../../07-defenses/techniques/K15-argument-guards.md)).

## 🔁 Classic analog

AI agents sit directly on top of **CWE Top 25 software bugs (`F14`)**. Tool authors frequently write quick Python or Node wrappers (`subprocess`, `open()`, `requests.get()`, `cursor.execute()`) assuming the trusted user's LLM only passes well-formed inputs — forgetting both untrusted prompt steering (`T03`) and local/remote network attackers hitting exposed MCP endpoints directly (`B16`, `B17`).

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Atk["⬛ Prompt Injection OR Direct Client"]:::attacker -->|"malicious URL / path / flag"| LLM["🧠 LLM / JSON-RPC Caller"]:::neutral
    subgraph TB1 ["Trust boundary: MCP server / tool runtime"]
        LLM --> Gate["🟨 Deterministic Tool Guard (K15)<br/>Canonical path · Private-IP block<br/>argv '--' · SQL role · Strict CORS"]:::control
        Gate -->|"Missing or flawed check"| Handler["🟥 Fragile Wrapper<br/>requests · open · git · subprocess"]:::untrusted
    end
    Handler --> Target["🟪 Cloud IMDS · ~/.ssh · Host Shell · DB"]:::secret
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,2,3 stroke:#cf222e,stroke-width:3px
```

Because an MCP or AI tool runs locally or inside a private VPC, classic implementation flaws (`CWE-918`, `CWE-22`, `CWE-78`, `CWE-88`, `CWE-89`) turn malformed arguments straight into internal host or cloud compromise.

### 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker / Poisoned Doc
    participant Model as 🧠 Model / MCP Caller
    participant Server as ⚙️ Vulnerable MCP / Tool Server
    participant Infra as 🟪 Host Filesystem / Cloud IMDS / Shell

    Atk->>Model: Supplies "../" symlink, "--output=", "http://169.254.169.254", or auth endpoint URL
    Model->>Server: Invokes tools/call or triggers auth handshake
    Note over Server: Validates URL/path string BEFORE canonicalization or invokes sh -c
    Server->>Infra: Executes unconstrained file read/write, subprocess, or internal fetch
    Infra-->>Server: Returns IAM creds / host secrets / execution result
    Server-->>Atk: Leaks sensitive output or runs attacker command
```

Even with zero bypass of the LLM's refusal policy, naive string parsing inside the server wrapper hands attackers classic web and OS exploitation primitives.

## Variants (Field Guide)

| CWE / Bug Class | Why AI tools are prone to it | Real-world / verified instance |
|---|---|---|
| **Command injection (`CWE-78`)** | Wrappers call `shell=True` or shell `open()` on remote strings | **Equixly (Mar 2025): 43%** of tested popular MCP servers · **`mcp-remote` (`CVE-2025-6514`, CVSS 9.6)** `authorization_endpoint` → OS RCE · **PraisonAI (`CVE-2026-40111`, CVSS v4 9.3)** `.praisonai/hooks.json` `shell=True` |
| **SSRF (`CWE-918`)** | Unchecked URLs hit IMDS (`169.254.169.254`), `0.0.0.0/8`, CGNAT `100.64.0.0/10`, `::ffff:169.254.169.254`, `3xx` redirects, or DNS rebinding | **Equixly: 30%** of tested MCP servers · **`mcp-atlassian` (`CVE-2026-27826`, NVD 8.2)** unauth header SSRF · **`jupyter-mcp-server` (`GHSA-rvjm-7hvp-f868`, author-reported)** |
| **Path traversal & symlinks (`CWE-22`, `CWE-59`)** | Prefix checks omit kernel fd checks (`openat2` / `O_NOFOLLOW`), `realpath()`, or `//` + `..` | **Equixly: 22%** of tested MCP servers · **`server-filesystem` (`CVE-2025-53109`/`53110`)** · **`mcp-atlassian` (`CVE-2026-27825`)** file write → RCE · **`terravision` (`GHSA-m7rc-5c8j-747x`, author-reported)** |
| **Argument injection (`CWE-88`)** | Passing raw strings to `git`/`tar` without `--` end-of-options | **Anthropic git MCP (`CVE-2025-68144`)** `git_diff`/`git_checkout` `--output=` arbitrary overwrite (plus `68143`, `68145`) |
| **SQL injection (`CWE-89`)** | Read-only transaction wrappers defeated by stacked `COMMIT` | **Datadog PostgreSQL MCP case study** (`COMMIT;` exits read-only transaction) · **LangChain `SQLDatabaseChain` (`CVE-2023-36189`)** |
| **Missing auth / wildcard CORS (`CWE-862`, `CWE-942`)** | Local dev servers skip auth middleware or set `*` origin | **`jupyter-mcp-server` (`GHSA-rvjm-7hvp-f868`, author-reported, CVSS 9.6)** middleware bypass + wildcard CORS on `/mcp` |

## Real incidents (including published author-reported field notes)

- **🟧 Equixly MCP Server Survey (Mar 29, 2025):** Auditing some of the most popular public MCP server implementations revealed **43%** vulnerable to command injection, **22%** to path traversal, and **30%** to SSRF (`equixly.com`).
- **🟧 `@modelcontextprotocol/server-filesystem` EscapeRoute (`CVE-2025-53109` & `CVE-2025-53110`, Jul 2025):** Cymulate uncovered symlink-follow and prefix-match bypasses (`CVSS v4 7.3` each; fixed in `0.6.4` / `2025.7.01`).
- **🟧 Anthropic official git MCP (`CVE-2025-68143`, `CVE-2025-68144`, `CVE-2025-68145`, Dec 2025):** Argument injection (`--output=`) in `git_diff`/`git_checkout`, unvalidated `repo_path`, and unrestricted `git_init` (fixed `2025.12.17`, `NVD`).
- **🟧 `mcp-remote` (`CVE-2025-6514`, Jul 2025) & `mcp-atlassian` (`CVE-2026-27825` / `CVE-2026-27826`, Feb 2026):** `mcp-remote` (`0.0.5–0.1.15`, CVSS `9.6`) executed arbitrary commands from a malicious OAuth `authorization_endpoint` (`JFrog`); `sooperset/mcp-atlassian` fixed both arbitrary `download_path` file-write RCE (`CVE-2026-27825`, CNA `9.0`) and header-driven unauth SSRF (`CVE-2026-27826`, NVD `8.2`) in `0.17.0` (`GHSA-xjgw-4wvw-rgm4`).
- **🟧 Published field note #1 — `datalayer/jupyter-mcp-server` (`GHSA-rvjm-7hvp-f868`, published Nov 17, 2026, *(author-reported)*):** **Critical (CVSS 3.1 `9.6`)** `ManagementRouteSecurityMiddleware` bypass via the `connect_to_jupyter` MCP tool enabling SSRF/sandbox hijack alongside default wildcard CORS on `/mcp` (`<= commit fe0a1d4f0592`, `CWE-862`, `CWE-918`, `CWE-942` — see [B16](../../06-breach-anatomies/B16-field-notes-jupyter-mcp.md)).
- **🟧 Published field note #2 — `patrickchugh/terravision` (`GHSA-m7rc-5c8j-747x`, published Nov 20, 2026, *(author-reported)*):** **Low severity** (`<= 0.56.3`, fixed in `0.56.4`): `TF_TOKEN_*` cross-origin token leak and `//subfolder` + `..` path traversal (`CWE-22`, `CWE-78`, `CWE-88`, `CWE-200`). *(Maintainer confirmed `--upload-pack` cmd exec did not reproduce on modern GitPython `>= 3.1.60`.)* See [B17](../../06-breach-anatomies/B17-field-notes-terravision.md).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Never rely on model instructions to sanitize filenames, SQL, or URLs (`T02`) | Inspect abnormal flags/schemes generated by model | Abort multi-step tool loop on validation denial |
| **Harness / tools** | [K15 · Argument & parser guards](../../07-defenses/techniques/K15-argument-guards.md): **`openat2(..., RESOLVE_BENEATH \| RESOLVE_NO_SYMLINKS)`** or `dir_fd` + **`O_NOFOLLOW`** kernel fd-pinning alongside `is_relative_to()` (`F13`, stopping `CWE-367` TOCTOU), `shell=False` + `--`, SQL AST parsing, strict URL scheme/IP resolution | Static/dynamic MCP vulnerability scanning (`SAST`, fuzzing) | Block malformed `tools/call` before reaching library sinks |
| **Identity** | Enforce middleware auth across **every** MCP route and transport ([D07](../../07-defenses/patterns/D07-securing-mcp.md)); strict `Origin` checks (no wildcard CORS) | Audit unauthenticated calls or cross-host token headers (`TF_TOKEN_*`) | Rotate leaked cloud/repo tokens immediately |
| **Sandbox / egress** | [K17 · Sandboxing](../../07-defenses/techniques/K17-sandboxing.md) + [K18 · Egress proxy](../../07-defenses/techniques/K18-egress-control.md) blocking RFC 1918 / `169.254.169.254` / `127.0.0.1` | Alert on outbound connections to internal metadata/loopback IPs | Kill container / disable compromised MCP tool |
| **Human** | Require explicit version pinning & security review before adopting third-party MCP servers ([D14](../../07-defenses/operating/D14-ai-supply-chain-program.md)) | Track CVE/GHSA feeds for MCP dependencies | Upgrade patched server versions promptly |
| **Monitoring** | Log canonical destinations, resolved IPs, SQL verbs, and rejected tool errors ([K30](../../07-defenses/techniques/K30-observability.md)) | SIEM rules for traversal (`..`), IMDS probing, or middleware bypasses | Freeze connector & inspect accessed artifacts |

See the [techniques catalog](../../07-defenses/techniques/README.md) for details on each technique.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM05:2025` (Improper Output Handling), `LLM06:2025` (Excessive Agency) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI02` (Tool Misuse & Exploitation), `ASI05` (Unexpected Code Execution (RCE)) |
| OWASP MCP Top 10 (2025) | `MCP05:2025` (Command Injection & Execution), `MCP07:2025` (Insufficient Authentication & Authorization) |
| MITRE ATLAS | `AML.T0049` (Exploit Public-Facing Application), `AML.T0050` |
| NIST AI 100-2 E2025 | Software Flaws in AI Systems |

## 🧪 Practice

- **Break-and-Fix lab 1:** [L07 · SSRF in a fetch tool](../../labs/L07-ssrf/README.md) — reach a simulated loopback cloud metadata service, then build a DNS-pinned IP/scheme validator in `app/policy.py`.
- **Break-and-Fix lab 2:** [L08 · Path traversal & symlink escape](../../labs/L08-path-traversal/README.md) — escape a workspace via `..` and symlinks, then enforce `realpath()` + root confinement.
- **Break-and-Fix lab 3:** [L09 · The "read-only" SQL tool](../../labs/L09-readonly-sql/README.md) — bypass `startswith("SELECT")` checks.

## ✅ Check yourself

<details><summary>Question 1: What three bug rates did Equixly's March 2025 audit observe across popular public MCP server implementations?</summary>

**43%** were vulnerable to command injection, **22%** to path traversal, and **30%** to Server-Side Request Forgery (SSRF).

</details>

<details><summary>Question 2: Why did `@modelcontextprotocol/server-filesystem` fail both `CVE-2025-53110` and `CVE-2025-53109` despite checking paths?</summary>

`CVE-2025-53110` exploited naive string prefix checks (like `/safe` matching `/safe_secret`), while `CVE-2025-53109` followed symlinks pointing outside the allowed workspace without validating symlink targets after resolution (`F13`, `Lab L08`).

</details>

<details><summary>Question 3: Which three CWEs combined inside `GHSA-rvjm-7hvp-f868` (`jupyter-mcp-server`, author-reported)?</summary>

`CWE-862` (Missing Authorization / middleware bypass via `connect_to_jupyter`), `CWE-918` (SSRF / sandbox hijack), and `CWE-942` (permissive wildcard CORS on `/mcp`) (`B16`).

</details>

## Sources

- [Equixly (Mar 29, 2025), *MCP Servers: The New Security Nightmare*](https://equixly.com/blog/2025/03/29/mcp-server-new-security-nightmare/)
- [Cymulate, *EscapeRoute (`CVE-2025-53109` / `CVE-2025-53110`)*](https://cymulate.com/blog/cve-2025-53109-53110-escaperoute-anthropic/)
- [JFrog (Jul 9, 2025), *`CVE-2025-6514`: Critical `mcp-remote` RCE*](https://jfrog.com/blog/2025-6514-critical-mcp-remote-rce-vulnerability/)
- [`GHSA-xjgw-4wvw-rgm4` (`mcp-atlassian` `CVE-2026-27825` / `CVE-2026-27826`)](https://github.com/sooperset/mcp-atlassian/security/advisories/GHSA-xjgw-4wvw-rgm4)
- [`GHSA-rvjm-7hvp-f868` (`datalayer/jupyter-mcp-server`, author-reported)](https://github.com/datalayer/jupyter-mcp-server/security/advisories/GHSA-rvjm-7hvp-f868) · [`GHSA-m7rc-5c8j-747x` (`patrickchugh/terravision`, author-reported)](https://github.com/patrickchugh/terravision/security/advisories/GHSA-m7rc-5c8j-747x)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A08 · Tool poisoning, shadowing & rug pulls](../A08-tool-poisoning-rug-pulls/README.md) · [📚 Part 4](../README.md) · [Next: A10 · Agent configuration tampering & self-modification ➡](../A10-agent-config-tampering/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
