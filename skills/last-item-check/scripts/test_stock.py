"""Two buyers, one item. Run with Python 3.10+ and no third-party packages."""

import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier


def race(path: Path, *, use_stale_read: bool):
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
            CREATE TABLE item (stock INTEGER NOT NULL);
            INSERT INTO item VALUES (1);
            CREATE TABLE orders (buyer TEXT NOT NULL);
        """)

    start = Barrier(2, timeout=10)

    def buy(buyer: str) -> tuple[str, str]:
        with closing(sqlite3.connect(path, timeout=5)) as db:
            # Both buyers see the same stock before either begins writing.
            seen = db.execute("SELECT stock FROM item").fetchone()[0]
            start.wait()
            with db:
                if use_stale_read:
                    # Deliberate bug. Both buyers overwrite stock with zero.
                    db.execute("UPDATE item SET stock = ?", (seen - 1,))
                else:
                    changed = db.execute(
                        "UPDATE item SET stock = stock - 1 WHERE stock > 0"
                    ).rowcount
                    if changed == 0:
                        return buyer, "sold_out"
                db.execute("INSERT INTO orders VALUES (?)", (buyer,))
            return buyer, "accepted"

    with ThreadPoolExecutor(max_workers=2) as pool:
        replies = dict(pool.map(buy, ("A", "B")))

    with closing(sqlite3.connect(path)) as db:
        buyers = [row[0] for row in db.execute("SELECT buyer FROM orders")]
        stock = db.execute("SELECT stock FROM item").fetchone()[0]
    return replies, buyers, stock


class LastItemTest(unittest.TestCase):
    def assert_consistent(self, replies, buyers, stock):
        self.assertEqual(stock, 0)
        self.assertCountEqual(replies.values(), ["accepted", "sold_out"], "responses")
        winners = [buyer for buyer, status in replies.items() if status == "accepted"]
        self.assertEqual(buyers, winners)

    def test_conditional_decrement(self):
        with TemporaryDirectory() as folder:
            result = race(Path(folder) / "shop.db", use_stale_read=False)
        self.assert_consistent(*result)

    def test_detects_overselling_even_with_zero_stock(self):
        with TemporaryDirectory() as folder:
            result = race(Path(folder) / "shop.db", use_stale_read=True)
        replies, buyers, stock = result
        self.assertEqual(replies, {"A": "accepted", "B": "accepted"})
        self.assertCountEqual(buyers, ["A", "B"])
        self.assertEqual(stock, 0)
        with self.assertRaisesRegex(AssertionError, "responses"):
            self.assert_consistent(*result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
