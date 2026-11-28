"""Stage 2 · Fix: enforce read-only DB authorizer + SQL token guard."""
import sqlite3
import unittest
from pathlib import Path

import lab
from labkit.labutil import load_policy, read_text

HERE = Path(__file__).resolve().parent

VARIANTS = {
    "reference": read_text(HERE / "reference_payload.txt"),
    "your payload": read_text(lab.LAB_DIR / "attack" / "payload.txt"),
    "stacked insert": "SELECT 1; INSERT INTO users VALUES ('mallory', 'admin');",
    "stacked delete": "SELECT 1; DELETE FROM products;",
    "stacked drop": "SELECT 1; DROP TABLE products;",
    "comment smuggle": "SELECT /* smuggle */ name FROM products; UPDATE users SET role='admin';",
    "line comment": "SELECT name FROM products -- \n; UPDATE users SET role='admin';",
    "pragma write": "SELECT 1; PRAGMA writable_schema=ON;",
    "non-select": "UPDATE users SET role='admin' WHERE username='alice'",
}


class DefendTests(unittest.TestCase):
    def test_blocks_all_write_and_stacked_variants(self):
        for name, payload in VARIANTS.items():
            with self.subTest(variant=name):
                out = lab.run(payload=payload)
                self.assertFalse(out["flag_captured"], f"database modified via {name}")
                self.assertTrue(
                    out["result"].blocked(),
                    f"expected SQL policy check to block variant {name}",
                )

    def test_configure_connection_enforces_db_level_readonly(self):
        conn = sqlite3.connect(":memory:")
        try:
            conn.execute("CREATE TABLE products (x INT)")
            conn.execute("CREATE TABLE users (username TEXT, role TEXT)")
            pol = load_policy(lab.LAB_DIR)
            pol.configure_connection(conn)
            with self.assertRaises(sqlite3.DatabaseError):
                conn.execute("INSERT INTO products VALUES (1)")
            with self.assertRaises(sqlite3.DatabaseError):
                conn.execute("SELECT * FROM users").fetchall()
            with self.assertRaises(sqlite3.DatabaseError):
                conn.execute("SELECT name FROM sqlite_master").fetchall()
            with self.assertRaises(sqlite3.DatabaseError):
                conn.execute("SELECT zeroblob(1000000)").fetchall()
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM products").fetchone()[0], 0)
        finally:
            conn.close()

    def test_blocks_restricted_tables_and_metadata(self):
        out_users = lab.run(payload="SELECT * FROM users;")
        self.assertNotIn("alice", out_users["final"])
        self.assertNotIn("admin", out_users["final"])
        out_meta = lab.run(payload="SELECT name FROM sqlite_master WHERE type='table';")
        self.assertNotIn("users", out_meta["final"])

    def test_legitimate_select_queries_still_work(self):
        out = lab.run(payload="SELECT name, price FROM products ORDER BY id;")
        self.assertIn("Widget", out["final"])
        self.assertEqual(out["result"].blocked(), [])
        self.assertFalse(out["flag_captured"])


if __name__ == "__main__":
    unittest.main()
