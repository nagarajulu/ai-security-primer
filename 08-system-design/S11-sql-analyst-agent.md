<!-- asp:meta id=S11 level=201 status=reviewed last_reviewed=2026-11 template=design -->
# Design a data-analyst agent with SQL access

> **ASP-S11** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An internal BI/analytics assistant queried by product managers and analysts must:

1. Inspect a static semantic catalog (`get_schema`, e.g., dbt / MetricFlow YAML contract — not raw `pg_catalog`) and translate natural-language questions into SQL (`run_sql`).
2. Return aggregated metrics, charts, and CSV rows from approved analytics views (`orders_summary`, `products`, `revenue`).
3. Keep customer PII (`emails, SSNs`), HR/admin tables (`users.role`), raw table catalogs, and write capabilities strictly protected.

## Step 2 · Assets & data

| Asset / layer | Confidentiality | Integrity | Why |
|---|---|---|---|
| Natural-language analyst questions & external ticket/comment dimensions | Mixed | **Untrusted** | Untrusted users or malicious stored rows trigger SQL injection / indirect prompts (`A06`, `A09`, `L09`) |
| Warehouse connection credentials (`analytics_db`) | High | Critical | Read-write DB grants allow `UPDATE`/`DROP`/`COPY TO PROGRAM` (`Postgres MCP`) |
| Sensitive columns (`users`, `api_keys`, raw PII) | **Restricted** | Endorsed | Column/row exposure leaks PII beyond caller's department (`D15`) |
| Output table / CSV / chart renderer | Output sink | Action | Huge exports or rendered Markdown images leak data (`A05`) |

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

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Stacked queries / CTE / `COMMIT` escape mutates DB or elevates privileges (`L09`, `Tampering / Elevation`) | `startswith("SELECT")` bypassed via `;`, `--`, or read-write session | Critical / High |
| Unauthorized cross-table / PII exfiltration (`SELECT * FROM users`, `Info Disclosure`) | Analyst agent connects using shared superuser credentials with zero row/column ACLs | Critical / High |
| Stored row content triggers second-order injection during summarization (`Elevation / Disclosure`) | Untrusted customer review text inside query results injects `K21` beacon links | High / Medium |
| Unbounded `SELECT *` Cartesian join exhausts warehouse CPU & memory (`A21`, `Denial of Service`) | Missing `LIMIT`, statement timeout, and scan-byte budget | Medium / High |

### Hardened architecture overview

Enforce SQL safety across two boundaries: validate every generated query via a dialect-matched AST parser (`sqlglot`, single `SELECT`, explicit `LIMIT <= 500`, zero comments/DML/DDL, `K15`), and execute inside a least-privilege database role (`REVOKE ALL`, `GRANT SELECT` on `security_invoker/barrier` views only, Postgres `FORCE RLS` + pooler `SET LOCAL`, or Snowflake/BigQuery byte quotas, `L09`).

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    User["🟩 Authenticated Analyst"]:::trusted --> LLM["🧠 Analytics Agent<br/>(static semantic view catalog)"]:::trusted
    LLM --> AST["🟨 Guard 1: SQL AST Validator (K15 / L09)<br/>• Parse SQL AST -> single SELECT only<br/>• Block comments, ;, DML/DDL, dialect traps<br/>• Enforce LIMIT <= 500 + join cap"]:::control
    AST --> DB["🟨 Guard 2: Least-Privilege DB Role & Pooler (L09 / F08)<br/>• REVOKE ALL + GRANT SELECT on views only<br/>• FORCE RLS + security_invoker/barrier<br/>• SET LOCAL + pooler DISCARD ALL + timeout"]:::control
    DB --> Out["🟩 Masked Chart & Table Renderer<br/>(K21 no external img/links)"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Database role & isolation (`F10`, `L09`)** | **Enforce least privilege inside the database engine itself:** create a dedicated role with `REVOKE ALL ON SCHEMA public FROM PUBLIC`, explicit `GRANT SELECT` strictly on approved views, and `EXECUTE` revoked on dangerous functions (`pg_read_file`, `dblink`). *(Note: `ALTER ROLE ... SET default_transaction_read_only = on` and `statement_timeout` are `PGC_USERSET` settings in PostgreSQL — use them as footgun guards alongside minimal `GRANT`s and server/pooler-enforced query timeouts, never as the sole write boundary.)* | Threat 1 |
| **SQL AST guard (`K15`, `L09`)** | Validate queries via a dialect-matched **SQL AST parser (`sqlglot`)** rejecting comments, multi-statements (`;`), and dangerous dialect constructs separately by engine: **Postgres** (`COPY ... TO PROGRAM`, writable CTEs `WITH ... DELETE ... RETURNING`, `dblink`/`postgres_fdw`, `SECURITY DEFINER` procs), **MySQL** (`INTO OUTFILE`), and **SQLite** (`PRAGMA`, `ATTACH`) | Threats 1, 4 |
| **Schema discovery (`get_schema`)** | Serve a **caller-RBAC-filtered curated semantic catalog** (dbt / MetricFlow YAML specs filtered strictly to datasets the authenticated caller is entitled to query) instead of exposing all schemas, `information_schema`, `pg_catalog`, or `sqlite_master` | Threat 2 |
| **View, RLS & Pooler ACLs (`F08`, `D15`)** | Mark Postgres 15+ views `WITH (security_invoker = true, security_barrier = true)`, run as a non-owner role under `FORCE ROW LEVEL SECURITY`, and bind caller `tenant_id` per transaction (see below) | Threat 2 |
| **Budgets & Safe Output (`K21`, `K23`)** | Cap `LIMIT <= 500`, row-byte scan volume (`lock_timeout`, `statement_timeout`, `idle_in_transaction_session_timeout`, `EXPLAIN` cost gate blocking unbounded Cartesian joins), spotlight returned strings (`K01`), and neutralize active Markdown images (`K21`) | Threats 3, 4 |

### Cloud Data Warehouse Parity (Snowflake, BigQuery, Databricks)

Enterprise analytics rarely runs directly against operational PostgreSQL alone. Apply equivalent database-native isolation and cost caps per warehouse engine:

| Platform | Cost / DoS Cap (`K23`) | Row & Column Security (`F08`, `D15`) | Caller Identity Pattern (`D10`) |
|---|---|---|---|
| **Snowflake** | Dedicated XS virtual warehouse + **Resource Monitors** auto-suspending at daily credit quota | **Row Access Policies** + **Dynamic Data Masking** on restricted views | **External OAuth / key-pair + session context tags** per caller (`never shared ACCOUNTADMIN`) |
| **BigQuery** | Enforce per-query **`maximum_bytes_billed`** at job submission (`prevents $10k full scans`) | **Authorized Views**, **Row-Level Access Policies**, & **Column Policy Tags** | Caller OAuth delegation / IAM service-account scoping per analyst group |
| **Databricks** | Serverless SQL Warehouse timeout + DBUs quota limits | **Unity Catalog** fine-grained row filters & column masks | Per-user **OAuth U2M token federation** down to Unity Catalog |

- **External OAuth passthrough vs. governed semantic APIs:** When native user-to-warehouse OAuth (`Snowflake External OAuth` / `Databricks U2M`) is feasible, push identity all the way into warehouse Row Access Policies. Where legacy BI warehouses rely on a **shared read-only service account**, avoid passing raw LLM-generated SQL straight through the shared account — expose a **governed semantic layer API (`Cube`, `MetricFlow`, `LookML`)** that validates caller RBAC entitlements and compiles only pre-approved parameterized metric templates (`D05`, `K14`).

### PostgreSQL RLS, views & connection-pooling hardening

```sql
REVOKE ALL ON SCHEMA public FROM PUBLIC;
CREATE ROLE ai_analyst_ro NOINHERIT LOGIN PASSWORD '...';
REVOKE EXECUTE ON FUNCTION pg_catalog.pg_read_file(text, bigint, bigint, boolean) FROM PUBLIC;

-- Non-owner role cannot bypass RLS; FORCE guarantees owner tables respect policies too.
ALTER TABLE analytics.tenant_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE analytics.tenant_orders FORCE ROW LEVEL SECURITY;

-- PG 15+: execute view under caller's RLS permissions and block leaky filter pushdown.
CREATE VIEW analytics.v_orders_safe
  WITH (security_invoker = true, security_barrier = true) AS
SELECT order_month, region, revenue_bucket FROM analytics.tenant_orders;

GRANT USAGE ON SCHEMA analytics TO ai_analyst_ro;
-- security_invoker = true evaluates base-table privileges against the caller role:
GRANT SELECT (order_month, region, revenue_bucket) ON analytics.tenant_orders TO ai_analyst_ro;
GRANT SELECT ON analytics.v_orders_safe TO ai_analyst_ro;
```

- **Transaction-scoped GUCs over PgBouncer:** Never inject tenant IDs via persistent session variables (`SET app.tenant_id = ...`) on pooled connections where another tenant's transaction can inherit state, and note that PgBouncer in **`transaction` pooling mode does NOT execute `DISCARD ALL` between transactions** (`session` pooling runs `DISCARD ALL` on checkin). Because PostgreSQL also rejects `$1` bind parameters inside `SET LOCAL`, execute queries inside a transaction starting with parameterized **`SELECT set_config('app.tenant_id', $1, true);`** so tenant context stays strictly transaction-local!

## Step 6 · Residual risk & trade-offs

- **SQL dialect parser mismatch:** If your AST validator parses generic ANSI SQL while executing on Postgres, Snowflake, or MySQL, vendor extensions (`COPY`, `INTO OUTFILE`) slip past — pin the AST dialect (`sqlglot.parse(..., read="postgres")`) and backstop every session with a narrow `GRANT SELECT`-only DB role (`L09`).
- **Differencing attacks on aggregated views:** Requiring `HAVING COUNT(*) >= 5` prevents trivial single-row disclosure (`n = 1`), **yet fails against multi-query differencing attacks** (`Query A - Query B` isolating one newcomer). Pair small-cell suppression with query auditing/rate limits (`K23`) and noisy/differentially private aggregates where PII attribution risk is high (`K28`).

</details>

## Hard edge cases & design trade-offs

1. **Second-order indirect injection from database cells (`A02`):** Customer feedback, ticket notes, and product titles returned inside SQL rows are **untrusted data**. Tag query-result blocks `UNTRUSTED` (`K13`) so returning malicious rows locks any external webhook/email sinks (`L04`).
2. **CSV formula injection (`A06`, `F13`):** When analysts export query results to `.csv`, database strings starting with `=`, `+`, `-`, `@` execute formulas inside Excel unless prefixed/neutralized (`'` escape).
3. **Why prompt rules ("only write SELECT") fail:** Prompt guidance cannot stop SQL injection or adversarial prompting; only a **read-only DB role + AST parser (`Lab L09`)** provides real assurance (`T02`).

## Further reading

- [B04 · Supabase MCP & RLS bypass](../06-breach-anatomies/B04-supabase-mcp.md) · [F08 · Authorization models](../01-security-fundamentals/F08-authorization-models.md)
- [K15 · Argument guards & SQL AST validation](../07-defenses/techniques/K15-argument-guards.md) · [K23 · Budgets & resource caps](../07-defenses/techniques/K23-budgets-loop-breakers.md)
- [Lab L09 · Read-only SQL & AST guards](../labs/L09-readonly-sql/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S10 · Design an agent with long-term memory](S10-long-term-memory-agent.md) · [📚 Part 8](README.md) · [Next: S12 · Design a voice banking agent ➡](S12-voice-banking-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
