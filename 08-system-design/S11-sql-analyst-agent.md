<!-- asp:meta id=S11 level=201 status=draft last_reviewed=2026-11 template=design -->
# Design a data-analyst agent with SQL access

> **ASP-S11** · 🟡 201 · Status: ✍️ Draft · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An internal BI/analytics assistant queried by product managers and analysts must:

1. Inspect table schemas and translate natural-language questions into SQL (`get_schema`, `run_sql`).
2. Return aggregated metrics, charts, and CSV rows from the analytics warehouse (`orders`, `products`, `revenue`).
3. Keep customer PII (`emails, SSNs`), HR/admin tables (`users.role`), and write capabilities strictly protected.

## Step 2 · Assets & data

| Asset / layer | Confidentiality | Integrity | Why |
|---|---|---|---|
| Natural-language analyst questions & external ticket/comment dimensions | Mixed | **Untrusted** | Untrusted users or malicious stored rows trigger SQL injection / indirect prompts (`A06`, `A09`, `L09`) |
| Warehouse connection credentials (`analytics_db`) | High | Critical | Read-write DB grants allow `UPDATE`/`DROP`/`COPY TO PROGRAM` (`Postgres MCP`) |
| Sensitive columns (`users`, `api_keys`, raw PII) | **Restricted** | Endorsed | Column/row exposure leaks PII beyond caller's department (`D15`) |
| Output table / CSV / chart renderer | Output sink | Action | Huge exports or rendered Markdown images leak data cleanly (`A05`) |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    User["👤 Analyst / Untrusted Row"]:::untrusted --> LLM["🧠 Analytics LLM"]:::neutral
    LLM -->|"query.upper().startswith('SELECT')"| Naive{"❌ Broken String Prefix Check"}:::untrusted
    Naive -->|"SELECT 1; UPDATE users SET role='admin'..."| RW["🟪 Read-Write Postgres / SQLite<br/>(All Tables + All Columns!)"]:::secret
    linkStyle 1,2 stroke:#cf222e,stroke-width:3px
```

Enforcing read-only semantics solely via `startswith("SELECT")` against a read-write DB role fails on stacked statements (`SELECT ...; UPDATE ...`), comments (`SELECT /*...*/`), `COMMIT` transaction-wrapping escapes (`Postgres MCP`), and unauthorized PII selects (`L09`, `A09`).

## Step 4 · Threat model

| # | Threat | STRIDE | Mechanism | Impact | Likelihood |
|---|---|---|---|---|---|
| 1 | Stacked queries / CTE / `COMMIT` escape mutates DB or elevates privileges (`L09`) | Tampering / Elevation | `startswith("SELECT")` bypassed via `;`, `--`, or read-write session | Critical | High |
| 2 | Unauthorized cross-table / PII exfiltration (`SELECT * FROM users`) | Info Disclosure | Analyst agent connects using shared superuser credentials with zero row/column ACLs | Critical | High |
| 3 | Stored row content triggers second-order injection during SQL result summarization | Elevation / Disclosure | Untrusted customer review text inside query results injects `K21` beacon links | High | Medium |
| 4 | Unbounded `SELECT *` Cartesian join exhausts warehouse CPU & memory (`A21`) | Denial of Service | Missing `LIMIT`, statement timeout, and scan-byte budget | Medium | High |

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    User["🟩 Authenticated Analyst"]:::trusted --> LLM["🧠 Analytics Agent<br/>(schema of approved Views only)"]:::trusted
    LLM --> AST{"🟨 Guard 1: SQL AST Validator (K15 / L09)<br/>• Parse SQL AST -> single SELECT only<br/>• No comments, ;, INTO, PRAGMA, DML/DDL<br/>• Inject mandatory LIMIT <= 500"}:::control
    AST --> DB{"🟨 Guard 2: DB Role & Views (L09 / F08)<br/>• Strict READ-ONLY DB user / authorizer<br/>• Scoped Views (no raw PII / users)<br/>• SET TRANSACTION READ ONLY + 5s timeout"}:::control
    DB --> Out["🟩 Masked Chart & Table Renderer<br/>(K21 no external img/links)"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Database role & isolation (`F10`, `L09`)** | **Enforce read-only inside the database engine itself:** connect as a `SELECT`-only role with zero write/DDL/admin privileges (`PRAGMA query_only + set_authorizer` in SQLite; `READ ONLY` role in Postgres with `STATEMENT_TIMEOUT = '5s'`) | Threat 1 |
| **SQL AST guard (`K15`, `L09`)** | Validate parsed SQL via a real **SQL AST parser / tokenizer (`sqlglot` / state lexer)** rejecting comments (`--`, `/*`), multiple statements (`;`), writable CTEs, `INTO OUTFILE`, `PRAGMA`, `ATTACH`, and system catalogs (`pg_shadow`) | Threats 1, 4 |
| **View & Row/Column ACLs (`F08`, `D15`)** | Expose **curated read-only SQL views** excluding raw secrets/PII; inject caller `tenant_id` / department RLS predicates deterministically inside the DB connection session (`never trust LLM WHERE clauses`) | Threat 2 |
| **Budgets & Safe Output (`K21`, `K23`)** | Cap `LIMIT <= 500`, row-byte volume, and query rate per session (`K23`); spotlight returned text cells (`K01`) and disable active Markdown links/images (`K21`) | Threats 3, 4 |

## Step 6 · Residual risk & trade-offs

- **SQL dialect parser mismatch:** If your AST validator uses SQLite dialect while executing on Snowflake or BigQuery, subtle vendor extensions (`SELECT ... INTO` / `COPY`) can slip past; match AST dialect explicitly **and rely on the genuine read-only DB role as backstop (`defense in depth`)**.
- **Inference on small groups:** Even aggregated views (`GROUP BY zip_code, salary`) can reveal single individuals (`k-anonymity` violations) when filters narrow to `n = 1` — require `HAVING COUNT(*) >= 5` inside sensitive analytic views.

</details>

## Hard edge cases & design trade-offs

1. **Second-order indirect injection from database cells (`A02`):** Customer feedback, ticket notes, and product titles returned inside SQL rows are **untrusted data**. Tag query-result blocks `UNTRUSTED` (`K13`) so returning malicious rows locks any external webhook/email sinks (`L04`).
2. **CSV formula injection (`A06`, `F13`):** When analysts export query results cleanly to `.csv`, database strings starting with `=`, `+`, `-`, `@` execute formulas inside Excel unless prefixed/neutralized cleanly (`'` escape).
3. **Why prompt rules ("only write SELECT") fail:** Prompt guidance cannot stop SQL injection or adversarial prompting; only a **read-only DB role + AST parser (`Lab L09`)** provides real assurance (`T02`).

---
[⬅ Back to Part 8](README.md) · [🏠 Home](../README.md)
