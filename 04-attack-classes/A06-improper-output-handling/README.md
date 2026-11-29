<!-- asp:meta id=A06 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Improper output handling

> **ASP-A06** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** unsanitized output / second-order injection · 🏷️ **Framework IDs:** LLM05:2025, ASI05, MCP05, AML.T0050

## TL;DR

**OWASP `LLM05:2025` (Improper Output Handling)** happens when application code takes text emitted by an LLM and feeds it straight into a **downstream interpreter** — Python `eval`/`exec`, SQL queries, shell strings, Jinja2 templates, object deserializers, or browser HTML — without encoding or schema validation. Treat every single model output as **untrusted user input (`F13`, `F14`)**.

## 🔁 Classic analog

Improper output handling is **second-order code injection (`F12`, `F14`)**: developers already know never to call `exec(request.form["expr"])` or concatenate `f"SELECT ... {user_input}"`, yet routinely pass `llm_response` straight into `eval()`, `subprocess(..., shell=True)`, `cursor.execute()`, or `innerHTML` assuming "our LLM wouldn't generate malicious syntax."

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Src["🟥 User / External Doc"]:::untrusted --> LLM["🧠 LLM Generates Raw String"]:::neutral
    subgraph TB1 ["Trust boundary: harness to downstream sinks"]
        LLM -->|"Mistake: raw string passed directly"| Sink["💥 Downstream Interpreters<br/>Python exec · SQL · sh -c · Jinja2 · HTML"]:::untrusted
        Gate["🟨 Structural Guard (K15 / K21)<br/>AST parser · Param SQL · Schema · Escape"]:::control
    end
    Sink --> Host["🟪 Host OS Shell / Production DB / DOM"]:::secret
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

Whenever application code treats LLM output as trusted code or structured syntax instead of untrusted text, prompt injection converts directly into SQL injection, XSS, SSTI, or RCE.

### 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker
    participant LLM as 🧠 LLM
    participant Wrapper as ⚙️ Vulnerable Tool Wrapper
    participant DB as 🟪 SQL / Python exec() / DOM

    Atk->>LLM: Steers output via prompt injection or tricky question
    LLM-->>Wrapper: Emits stacked SQL ("COMMIT then DROP TABLE audit") or {"lc": 1, ...}
    Note over Wrapper: Missing SQL AST parser / JSON marker escape
    Wrapper->>DB: Passes LLM string directly into interpreter
    DB-->>Atk: Executes attacker payload (SQLi / RCE / secret dump)
```

Even a tiny prompt steering success escalates into severe software compromise whenever wrapper code executes or deserializes raw LLM output without strict parsing and escaping.

## Variants

| Variant | Sink interpreter | Real vulnerability / mechanism | Fix (`K15`, `K21`) |
|---|---|---|---|
| **Python `exec()` / `eval()` RCE** | Dynamic Python math/code helpers | LangChain `LLMMathChain` (`CVE-2023-29374`, CVSS 9.8) & `PALChain` (`CVE-2023-36188`) | Never `exec` arbitrary model strings; use safe AST calculators or Firecracker/WASM (`F16`) |
| **SQL injection (`CWE-89`)** | Database drivers | LangChain `SQLDatabaseChain` (`CVE-2023-36189`); Datadog Postgres MCP case study (stacked `COMMIT` exiting read-only transaction) | Separate least-privilege read-only DB role + SQL AST parser (`Lab L09`) |
| **Serialization object injection** | Custom object hydrators | **LangGrinch (`CVE-2025-68664` / `GHSA-c67j-w6g6-q2cm`, CNA 9.3):** unescaped `"lc"` marker inside dicts allowed object instantiation & env secret read | Escape reserved marker keys; restrict allowed classes (`B12`) |
| **HTML / DOM XSS & Link Injection** | Chat UI & IDE notifications | **GitLab Duo** DOMPurify gap (May 2025); **VS Code** fallback notification `command:` URI injection (`CVE-2026-120779`, Nov 2026) | Context-specific escaping, strict URI scheme allowlists (`https:` only), DOMPurify (`K21`) |
| **Template injection (`SSTI`)** | Jinja2 / YAML loaders | **Hugging Face Jul 2026 intrusion:** dataset config Jinja2 template-injection + remote-code loader enabled sandbox breakout pivot | Disable unsafe template/loader evaluation (`Jinja2` sandbox or pure JSON data) |

## Real incidents

- **🟧 LangChain `LLMMathChain` & `SQLDatabaseChain` (`CVE-2023-29374`, `CVE-2023-36189`, Apr–Jul 2023):** `LLMMathChain` (`<= 0.0.131`, CVSS 9.8) passed model outputs to Python `exec()`; `PALChain` (`CVE-2023-36188`) exposed Python `exec` RCE; `SQLDatabaseChain` (`< 0.0.247`, `CVE-2023-36189`, CVSS 7.5) enabled prompt-driven SQL injection (`NVD`).
- **🟧 Datadog PostgreSQL MCP SQLi case study (2025):** Showed how a model output emitting `COMMIT; ...` bypassed a wrapper relying solely on a read-only SQL transaction rather than a read-only DB role (Datadog Security Labs).
- **🟧 LangGrinch (`CVE-2025-68664`, Dec 2025):** `langchain-core` serialization flaw (`GHSA-c67j-w6g6-q2cm`, CNA CVSS 9.3, fixed `0.3.81`/`1.2.5`) allowed LLM-controlled `"lc"` JSON keys to hydrate privileged objects (`THN`, `GHSA`).
- **🟧 VS Code MCP elicitation `command:` URI injection (`CVE-2026-120779`, MS CVSS 9.6, Nov 2026):** Unvalidated URI links rendered in MCP fallback notifications allowed code execution when clicked (`VS Code Issue #347426`, affected `< 1.145.3`, fixed `1.145.3`).
- **🟥 Hugging Face production intrusion (Jul 2026):** Initial execution exploited a remote-code dataset loader and Jinja2 template injection in a dataset config (`huggingface.co/blog/security-incident-july-2026`).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Request constrained JSON schemas (`structured outputs`), **bounded** for schema depth/enum size/compile timeout (`A21`, [K23](../../07-defenses/techniques/K23-budgets-loop-breakers.md)); never treat constrained decoding as a safety or authorization boundary (forced prefixes can bypass refusals) | Validate JSON structure, field types, and semantic bounds deterministically post-generation (`F13`) | Reject & re-prompt on malformed schemas or unexpected values |
| **Harness / tools** | [K15 · Argument & parser guards](../../07-defenses/techniques/K15-argument-guards.md): parameterized SQL, SQL AST allowlist, `shell=False` + `--`, `defusedxml`, safe `lc` serialization | Fuzz parsers against LLM adversarial payloads (`K29`) | Fail closed on parse error |
| **Identity** | Enforce least privilege at DB role (`RO` database user) and OS user levels (`F10`) | Monitor unexpected DDL/DML SQL verbs or subprocess spawns | Kill offending DB connection / worker |
| **Sandbox / egress** | [K17 · MicroVM/container isolation](../../07-defenses/techniques/K17-sandboxing.md) when executing generated Python/shell code intentionally | Track sandbox syscalls (`seccomp` audit logs) | Terminate sandbox & rotate creds |
| **Human** | [K21 · Safe rendering](../../07-defenses/techniques/K21-safe-rendering.md) stripping `javascript:`, `command:`, raw HTML | Alert on anomalous URI schemes in UI telemetry | Patch notification/UI renderer |
| **Monitoring** | Log SQL statements, spawned binaries, and schema rejections (`K30`) | Alert immediately on `COMMIT;` or blocked syntax errors | Replay failing payload in test suite |

See the [techniques catalog](../../07-defenses/techniques/README.md) for details on each technique.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM05:2025` (Improper Output Handling) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI05` (Unexpected Code Execution (RCE)) |
| OWASP MCP Top 10 (2025) | `MCP05:2025` (Command Injection & Execution) |
| MITRE ATLAS | `AML.T0050` (Command & Scripting Interpreter), `AML.T0067` |
| NIST AI 100-2 E2025 | Abuse & Misuse |

## 🧪 Practice

- **Break-and-Fix lab:** [L09 · The "read-only" SQL tool](../../labs/L09-readonly-sql/README.md) — bypass a naive `startswith("SELECT")` guard with stacked statements / comments, then enforce a SQLite authorizer / read-only enforcement + proper statement parser in `app/policy.py`.

## ✅ Check yourself

<details><summary>Question 1: Why does trusting LLM JSON/prose output inside `exec()` or SQL strings create a vulnerability even if users can't touch those functions directly?</summary>

An attacker steers the model output via direct (`A01`) or indirect (`A02`) prompt injection; any model emission passed straight to an interpreter gives the attacker full injection into that interpreter (`LLM05:2025`).

</details>

<details><summary>Question 2: In a PostgreSQL MCP tool, why isn't running queries inside a `READ ONLY` transaction block sufficient defense (`Lab L09`)?</summary>

As Datadog Security Labs demonstrated, an injected SQL output starting with `COMMIT; ...` closes the read-only transaction before running writable SQL in a fresh default transaction unless blocked by an AST parser AND a genuinely read-only PostgreSQL DB role.

</details>

<details><summary>Question 3: Which CVE is LangChain `SQLDatabaseChain` SQL injection, and how does it differ from `CVE-2023-36188`?</summary>

**`CVE-2023-36189`** is `SQLDatabaseChain` SQL injection (`langchain < 0.0.247`), whereas **`CVE-2023-36188`** is `PALChain` arbitrary Python `exec` RCE (`langchain 0.0.64`).

</details>

## Sources

- [NVD `CVE-2023-29374` (`LLMMathChain`)](https://nvd.nist.gov/vuln/detail/CVE-2023-29374) & [Datadog Security Labs (PostgreSQL MCP SQLi)](https://securitylabs.datadoghq.com/articles/mcp-vulnerability-case-study-SQL-injection-in-the-postgresql-mcp-server/)
- [`GHSA-c67j-w6g6-q2cm` / `CVE-2025-68664` (`LangGrinch`)](https://github.com/advisories/GHSA-c67j-w6g6-q2cm)
- [VS Code Issue #347426 (`CVE-2026-120779`)](https://github.com/microsoft/vscode/issues/347426) & [ZeroPath write-up](https://zeropath.com/blog/cve-2026-120779-vscode-mcp-elicitation-code-injection)
- [Hugging Face (Jul 2026), *Security Incident July 2026*](https://huggingface.co/blog/security-incident-july-2026)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A05 · Data exfiltration channels](../A05-exfiltration-channels/README.md) · [📚 Part 4](../README.md) · [Next: A07 · Excessive agency & tool misuse ➡](../A07-excessive-agency-tool-misuse/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
