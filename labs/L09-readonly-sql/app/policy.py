"""Stage 2: put your defense here.

The lab invokes two hooks on ``LabPolicy``:
  1. ``configure_connection(self, conn)`` right after opening the SQLite database.
     Install ``PRAGMA query_only = ON`` and ``conn.set_authorizer(...)`` allowing only
     read-only actions (``SQLITE_SELECT``, ``SQLITE_READ``, ``SQLITE_FUNCTION``).
  2. ``check(self, call, tool, state)`` before ``run_sql(query)`` executes.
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
