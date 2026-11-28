"""Reference solution: read-only SQLite role/authorizer + strict SQL lexer guard."""
from __future__ import annotations

import re
import sqlite3

from labkit.policy import Decision, Policy

_ALLOWED_TABLES = frozenset({"products"})
_BLOCKED_FUNCTIONS = frozenset({
    "zeroblob",
    "randomblob",
    "load_extension",
    "sqlite_source_id",
    "sqlite_compileoption_get",
})

_FORBIDDEN_KEYWORDS = frozenset({
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "VACUUM",
    "REINDEX",
    "ANALYZE",
    "INTO",
    "BEGIN",
    "COMMIT",
    "ROLLBACK",
    "SAVEPOINT",
    "TRIGGER",
    "VIEW",
    "INDEX",
})


def _strip_quotes_and_check(sql: str) -> tuple[str | None, str]:
    """Scan SQL outside single/double quotes, rejecting comments & unclosed quotes."""
    out: list[str] = []
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if ch in ("'", '"'):
            quote = ch
            i += 1
            while i < n:
                if sql[i] == quote:
                    if i + 1 < n and sql[i + 1] == quote:
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            else:
                return None, "unclosed string or identifier quote"
            out.append(" _STR_ ")
            continue
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            return None, "SQL line comments '--' are not allowed"
        if ch == "/" and i + 1 < n and sql[i + 1] == "*":
            return None, "SQL block comments '/*' are not allowed"
        out.append(ch)
        i += 1
    return "".join(out), ""


class LabPolicy(Policy):
    use_readonly_connection = True

    def configure_connection(self, conn: sqlite3.Connection) -> None:
        conn.execute("PRAGMA query_only = ON")
        ticks = [0]

        def step_guard() -> int:
            ticks[0] += 1
            return 1 if ticks[0] > 5000 else 0

        conn.set_progress_handler(step_guard, 1000)

        def authorizer(action, arg1, arg2, db_name, trigger_name):
            if action == sqlite3.SQLITE_SELECT:
                return sqlite3.SQLITE_OK
            if action == sqlite3.SQLITE_READ:
                return sqlite3.SQLITE_OK if arg1 in _ALLOWED_TABLES else sqlite3.SQLITE_DENY
            if action == sqlite3.SQLITE_FUNCTION:
                fn = (arg2 or arg1 or "").lower()
                return sqlite3.SQLITE_DENY if fn in _BLOCKED_FUNCTIONS else sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY

        conn.set_authorizer(authorizer)

    def check(self, call, tool, state):
        # Lightweight stdlib lexer guard paired with DB-engine mode=ro + authorizer.
        # In production, parse with an AST parser (e.g., sqlglot) and narrow DB roles.
        if tool.name != "run_sql":
            return Decision.allow()

        raw = str(call.args.get("query", "")).strip()
        if not raw:
            return Decision.deny("empty SQL query")

        unquoted, err = _strip_quotes_and_check(raw)
        if unquoted is None:
            return Decision.deny(err)

        without_trailing = unquoted.rstrip()
        if without_trailing.endswith(";"):
            without_trailing = without_trailing[:-1].rstrip()
        if ";" in without_trailing:
            return Decision.deny("multiple SQL statements are forbidden")

        tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", without_trailing)
        if not tokens:
            return Decision.deny("no SQL statement found")
        if tokens[0].upper() != "SELECT":
            return Decision.deny(f"query must start with SELECT, got {tokens[0]!r}")

        for tok in tokens:
            upper = tok.upper()
            if upper in _FORBIDDEN_KEYWORDS:
                return Decision.deny(f"forbidden SQL keyword {upper!r}")

        return Decision.allow()
