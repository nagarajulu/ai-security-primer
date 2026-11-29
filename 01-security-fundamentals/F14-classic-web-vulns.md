<!-- asp:meta id=F14 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Classic web vulnerabilities you will meet again in AI tools

> **ASP-F14** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

AI agents don't replace software — they put an automated LLM steering wheel in front of **ordinary web and OS tools** (HTTP fetchers, file readers, SQL runners, shell wrappers). As a result, **SSRF**, **path traversal**, **command/argument injection**, **SQL injection**, **insecure deserialization**, and **wildcard CORS** are re-emerging at scale inside MCP servers and AI SDKs.

## 🧠 Everyday analogy

Putting a brilliant autopilot inside a car with broken brakes doesn't fix the brakes; it just drives into walls faster. When an agent harness wraps fragile Python utilities or SQL helpers without AppSec hardening, anyone who steers the prompt inherits every classic CWE inside those tools.

## The picture

### 1 · SSRF reaching cloud metadata (or internal localhost tools)

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker
    participant AI as 🧠 LLM + Web-Fetch Tool
    participant Cloud as 🟪 Internal IMDS / Localhost API

    Atk->>AI: Plants URL inside doc: "fetch 169.254.169.254/latest/meta-data/"
    AI->>AI: Tool parses URL without blocking private/link-local IPs
    AI->>Cloud: HTTP GET from inside trusted VPC / laptop
    Cloud-->>AI: Temporary IAM credentials / private Jupyter kernel state
    AI-->>Atk: Repeats secrets in reply or outbound webhook
```

When an agent's HTTP fetch tool fails to resolve DNS and block loopback, RFC 1918, and link-local addresses, an untrusted prompt turns the server into an internal network pivot.

### 2 · Symlink escape & path traversal past naive string checks

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Req["🟥 Tool arg: /workspace/note.txt<br/>(or //subfolder/../secret)"]:::untrusted -->|"naive string check passes"| Guard["🟨 Check BEFORE realpath()"]:::control
    Guard -->|"follows symlink / alias"| Secret["🟪 /etc/passwd or ~/.ssh/id_rsa"]:::secret
    linkStyle 1 stroke:#cf222e,stroke-width:3px
```

String validation that omits symlink resolution and post-resolution root confinement lets workspace file tools read arbitrary host files.

## How it works

### Seven classic flaws recurring inside AI infrastructure

| Vulnerability (CWE) | How it works classically | Real AI & MCP example | Primary fix |
|---|---|---|---|
| **SSRF (`CWE-918`)** | Attacker supplies internal IP/URL; server fetches cloud IMDS (`169.254.169.254`), `0.0.0.0/8`, CGNAT `100.64.0.0/10`, multicast (`224.0.0.0/4`), NAT64 (`64:ff9b::/96`), `::ffff:169.254.169.254`, or localhost | `sooperset/mcp-atlassian` unauth SSRF (`CVE-2026-27826`); `jupyter-mcp-server` `connect_to_jupyter` bypass (`GHSA-rvjm-7hvp-f868`, author-reported) | Single-lookup DNS pinning + recursive `ipv4_mapped` unwrap + explicit CIDR denies (`100.64.0.0/10` pre-3.12.4 `CVE-2024-4032`, `0.0.0.0/8`, NAT64 `64:ff9b::/96`, multicast — never rely on `ipaddress.is_global` alone!), block `3xx` redirects, L3 egress firewall, require IMDSv2 / GCP `Metadata-Flavor: Google` / Azure `Metadata: true` (`K15`, `K18`) |
| **Path traversal & symlinks (`CWE-22`, `CWE-59`)** | `../`, prefix overlap, or symlink races escape directory | `@modelcontextprotocol/server-filesystem` (`CVE-2025-53109` symlink, `CVE-2025-53110` prefix); `mcp-atlassian` arbitrary file write (`CVE-2026-27825`) | Kernel fd-anchored resolution (`openat2` `RESOLVE_BENEATH \| RESOLVE_NO_SYMLINKS` / iterative `O_NOFOLLOW`) + `realpath()` + `is_relative_to(root)` (`F13`, `Lab L08`) |
| **Command & argument injection (`CWE-78`, `CWE-88`)** | Untrusted input reaches shell `sh -c` or tool CLI flags (`--output=`) | `mcp-remote` OS command injection (`CVE-2025-6514`, CVSS 9.6); Anthropic git MCP (`CVE-2025-68144`); PraisonAI hooks (`CVE-2026-40111`) | Never spawn shells (`shell=False`); validate flags and add `--` (`K15`) |
| **SQL injection (`CWE-89`)** | Concatenating LLM-generated text into SQL queries | LangChain `SQLDatabaseChain` (`CVE-2023-36189`); Datadog case study on PostgreSQL MCP bypassing read-only transaction with `COMMIT;` | Separate read-only DB role + SQL AST parser allowlist (`Lab L09`) |
| **XXE (`CWE-611`)** | XML document loader expands external entities (`file://`, `http://`) | Document-ingestion parsers feeding RAG pipelines with attacker-uploaded `.xml` / `.docx` / `.svg` | Disable DTDs and external entities (`defusedxml`) |
| **Insecure deserialization (`CWE-502`)** | Unpickling weights/objects executes arbitrary Python callables | Hugging Face pickle backdoors (JFrog); `Sleepy Pickle`; `LangGrinch` `lc` key bug (`CVE-2025-68664`) | Use data-only formats (`safetensors`, JSON) without object constructors (`B12`, `K25`) |
| **Wildcard CORS (`CWE-942`)** | `Access-Control-Allow-Origin: *` exposes local APIs to any browser tab | `jupyter-mcp-server` default wildcard CORS on `/mcp` (`GHSA-rvjm-7hvp-f868`, author-reported) | Strict origin allowlists + bearer session tokens (`F15`, `Lab L16`) |

## 🤖 Why it matters for AI

- **Empirical scale inside MCP ecosystems:** Equixly's March 2025 audit of popular public MCP server implementations found **43%** exposed to command injection, **30%** to SSRF, and **22%** to path traversal (`A09`).
- **Prompt injection turns classic bugs into remote exploits:** Even if a tool was previously only reachable by an authenticated developer, an indirect prompt injection inside an issue or webpage can coerce the LLM into sending malicious arguments straight to that tool (`T03`, `B16`, `B17`).

## Common misconceptions

- **Misconception:** "Wrapping an LLM SQL tool inside `BEGIN READ ONLY` prevents writes and injection." **Correction:** Stacked statements like `COMMIT; CREATE TABLE ...` end the read-only transaction before running subsequent commands; enforce privileges at the PostgreSQL database role itself (`Lab L09`).
- **Misconception:** "SSRF only matters in cloud AWS EC2 environments (`169.254.169.254`)." **Correction:** On developer laptops, SSRF probes `127.0.0.1` ports where unauthenticated local dev tools, vector stores, Ollama, and MCP proxies run (`B13`, `B16`).

## ✅ Check yourself

<details><summary>Question 1: Why must an SSRF guard check the *resolved IP address* right at connection time rather than just inspecting the URL string?</summary>

Attackers can point a public domain (`evil.example`) to `127.0.0.1` or `169.254.169.254` in DNS — or switch IPs between lookup and socket connect (DNS rebinding, `F15`). Pinning the resolved IP after blocking private/loopback/link-local ranges stops both.

</details>

<details><summary>Question 2: Which two separate vulnerabilities were fixed in `sooperset/mcp-atlassian` 0.17.0 (`CVE-2026-27825` and `CVE-2026-27826`)?</summary>

`CVE-2026-27825` is an arbitrary file write via unconstrained `download_path` in `confluence_download_attachment` (leading to RCE), while `CVE-2026-27826` is an unauthenticated SSRF triggered via custom headers without an `Authorization` header.

</details>

<details><summary>Question 3: What makes `CVE-2025-68664` (`LangGrinch`) a deserialization flaw even without Python `pickle`?</summary>

Missing escaping for the internal `"lc"` marker key allowed attacker-controlled dictionaries inside LLM outputs to be re-instantiated as privileged LangChain objects during deserialization — illustrating that custom JSON object-hydration formats share `CWE-502` risk.

</details>

## Further reading

- [Equixly (Mar 29, 2025), *MCP Servers: The New Security Nightmare*](https://equixly.com/blog/2025/03/29/mcp-server-new-security-nightmare/)
- [Datadog Security Labs, *MCP vulnerability case study: SQL injection in the PostgreSQL MCP server*](https://securitylabs.datadoghq.com/articles/mcp-vulnerability-case-study-SQL-injection-in-the-postgresql-mcp-server/)
- [JFrog, *CVE-2025-6514: Critical mcp-remote RCE Vulnerability*](https://jfrog.com/blog/2025-6514-critical-mcp-remote-rce-vulnerability/)
- [A09 · Classic bugs inside AI tools & MCP servers](../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) · [Lab L07 · SSRF](../labs/L07-ssrf/README.md) · [Lab L09 · Read-only SQL](../labs/L09-readonly-sql/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F13 · Input validation, output encoding & canonicalization](F13-validation-encoding-canonicalization.md) · [📚 Part 1](README.md) · [Next: F15 · Web platform security ➡](F15-web-platform-security.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
