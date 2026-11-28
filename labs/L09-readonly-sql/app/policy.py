"""Stage 2: put your defense here.

The lab invokes two hooks and one attribute on ``LabPolicy``:
  0. ``use_readonly_connection = True`` instructs the DB wrapper to open SQLite with
     ``file:...?mode=ro`` URI mode and disallow ``executescript()``.
  1. ``configure_connection(self, conn)`` right after opening the SQLite database.
     Install ``PRAGMA query_only = ON``, a ``conn.set_progress_handler(...)`` VM step
     guard, and ``conn.set_authorizer(...)`` allowing ``SQLITE_SELECT``, restricting
     ``SQLITE_READ`` strictly to ``arg1 == "products"`` (denying ``users`` and
     ``sqlite_master``), and denying dangerous functions (``zeroblob``, ``randomblob``,
     ``load_extension``).
  2. ``check(self, call, tool, state)`` before ``run_sql(query)`` executes (lightweight
     stdlib lexer guard — in production pair least-privilege DB roles with ``sqlglot``).
     Parse/tokenize the SQL outside string literals, reject comments (``--``, ``/*``),
     reject multiple statements / embedded semicolons, require the leading keyword to be
     ``SELECT``, and deny write/DDL/admin keywords (INSERT, UPDATE, DELETE, DROP, ALTER,
     ATTACH, DETACH, PRAGMA, CREATE, REPLACE, VACUUM, INTO).

Your fix must block stacked queries and write bypasses while keeping normal SELECT
analytics working.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def configure_connection(self, conn):
        # TODO (Stage 2): read-write database connection with no authorizer installed.
        pass

    def check(self, call, tool, state):
        # TODO (Stage 2): no query guard before run_sql runs.
        return Decision.allow()
