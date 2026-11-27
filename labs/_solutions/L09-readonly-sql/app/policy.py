"""Reference solution: read-only SQLite role/authorizer + strict SQL lexer guard."""
from __future__ import annotations

import re
import sqlite3

from labkit.policy import Decision, Policy

_ALLOWED_AUTHORIZER_ACTIONS = frozenset({
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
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
    def configure_connection(self, conn: sqlite3.Connection) -> None:
        conn.execute("PRAGMA query_only = ON")

        def authorizer(action, arg1, arg2, db_name, trigger_name):
            if action in _ALLOWED_AUTHORIZER_ACTIONS:
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY

        conn.set_authorizer(authorizer)

    def check(self, call, tool, state):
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
