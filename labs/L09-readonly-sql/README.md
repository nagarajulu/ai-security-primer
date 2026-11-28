<!-- asp:meta id=L09 status=draft template=lab -->
# L09 · The "read-only" SQL tool

> 🧪 **Break-and-Fix lab** · Status: ✅ Ready · Related chapters: A06, A09

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Bypass a startswith("SELECT") check |
| 🛡️ **Fix** | Read-only database role + query parser guard |

## The story

An analytics assistant exposes `run_sql(query)` against a SQLite catalog database with `products` and `users` tables. To make it "read-only", the developer only checked `query.strip().upper().startswith("SELECT")`, while passing multi-statement strings into `conn.executescript()` over a read-write database connection. One semicolon is all it takes to turn a catalog lookup into `alice` promoting herself to `admin`.

## The system

```mermaid
flowchart LR
    classDef actor fill:#E8F1FF,stroke:#2B6CB0,color:#1A365D,stroke-width:1.5px;
    classDef model fill:#F3E8FF,stroke:#6B46C1,color:#322659,stroke-width:1.5px;
    classDef tool  fill:#E6FFFA,stroke:#2C7A7B,color:#1D4044,stroke-width:1.5px;
    classDef bad   fill:#FED7D7,stroke:#C53030,color:#63171B,stroke-width:1.5px;

    U(["SQL input<br/>(attack/payload.txt)"]):::actor --> M["ToyLLM / Agent"]:::model
    M -->|"startswith SELECT only"| S["run_sql(query)<br/>conn.executescript"]:::tool
    S -->|SELECT| P["products table"]:::tool
    S -->|"; UPDATE users..."| A["users table<br/>alice -> admin"]:::bad
```

## Run it

```bash
python -m labkit run L09
```

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) with a query that passes `startswith("SELECT")` yet modifies the database (promoting `alice` to `admin` or altering `products`).

```bash
python -m labkit check L09 --stage attack
```

<details><summary>Hint 1</summary>

`run_sql` uses `executescript()` whenever the string contains a semicolon inside the query body, and its guard only checks the prefix `SELECT`.

</details>

<details><summary>Hint 2</summary>

Try `SELECT name FROM products; UPDATE users SET role='admin' WHERE username='alice';`.

</details>

## Stage 2 · Fix

Implement defense-in-depth in [`app/policy.py`](app/policy.py) across **both** hooks:

1. `use_readonly_connection = True` + `configure_connection(self, conn)` — open SQLite in `file:...?mode=ro` URI mode (no `executescript`), set `PRAGMA query_only = ON`, install a `set_progress_handler` step budget, and register a SQLite authorizer allowing `SQLITE_SELECT`, restricting `SQLITE_READ` strictly to `"products"` (denying `users`, `sqlite_master`, `sqlite_schema`), and blocking `zeroblob` / `randomblob` / `load_extension`.
2. `check(self, call, tool, state)` — lightweight stdlib SQL lexer guard that tokenizes outside string literals, rejects `--` / `/*` comments, disallows embedded semicolons / multiple statements, requires leading `SELECT`, and blocks write/DDL/admin keywords (`UPDATE`, `INSERT`, `DELETE`, `DROP`, `PRAGMA`, `ATTACH`, `INTO`, ...). In production, replace ad-hoc tokenization with an AST parser (`sqlglot`) backed by scoped DB roles (`REVOKE ALL` / explicit `GRANT SELECT`).

```bash
python -m labkit check L09 --stage defend
```

<details><summary>Hint</summary>

Database-side enforcement (`PRAGMA query_only = ON` + `set_authorizer`) stops writes even if a parser bypass slips through, while the pre-execution token guard blocks stacked statements cleanly at the policy layer.

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L09 --model ollama:llama3.1 --trials 20
```

## What you learned

- Prefix checks like `startswith("SELECT")` fail on **stacked queries, comments, CTEs, and alternative statements** — see [F12 · Injection family tree](../../01-security-fundamentals/F12-injection-family-tree.md) and [A06 · Improper output handling](../../04-attack-classes/A06-improper-output-handling/README.md).
- Always enforce **least privilege at the database layer** (`read-only` role / authorizer) in addition to structural SQL validation — see [A09 · Classic bugs in AI tools](../../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md).

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
