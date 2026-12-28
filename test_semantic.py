import unittest
import sqlite3
from semantic import fixture, ask, Context, compile_query


class Questions(unittest.TestCase):
    def setUp(self):
        self.db = fixture()
        self.addCleanup(self.db.close)
        self.ctx = Context("atlas", "analyst")

    def test_totals(self):
        for tenant, values in [
            ("atlas", [290, 320, 30, 3]),
            ("cedar", [1100, 1400, 300, 2]),
        ]:
            for metric, value in zip(
                ["net revenue", "gross revenue", "refunds", "order count"], values
            ):
                self.assertEqual(
                    ask(self.db, metric, Context(tenant, "analyst")), [(value,)]
                )

    def test_regions(self):
        self.assertEqual(
            ask(self.db, " What is net revenue BY region? ", self.ctx),
            [("east", 70), ("west", 220)],
        )
        self.assertEqual(ask(self.db, "refunds in west", self.ctx), [(20,)])

    def test_role(self):
        ctx = Context("atlas", "support")
        with self.assertRaises(PermissionError):
            ask(self.db, "net revenue", ctx)
        self.assertEqual(ask(self.db, "order count", ctx), [(3,)])

    def test_scope(self):
        for ctx in (Context("atlas", "guest"), Context("other", "analyst")):
            with self.assertRaises(PermissionError):
                ask(self.db, "refunds", ctx)

    def test_ambiguous(self):
        for q in [
            "revenue",
            "gross revenue for cedar",
            "refunds in north",
            "order count yesterday",
            "refunds;",
            "show customer names",
            "net revenue in east or west",
        ]:
            with self.assertRaises(ValueError):
                ask(self.db, q, self.ctx)

    def test_read_only(self):
        with self.assertRaises(sqlite3.OperationalError):
            self.db.execute("CREATE TABLE extra (x INT)")

    def test_bindings(self):
        sql, args = compile_query("order count in east", self.ctx, "snowflake")
        self.assertEqual(sql.count("%s"), 2)
        self.assertEqual(args, ("atlas", "east"))
        for s in args:
            self.assertNotIn(s, sql)
