"""Startup load time.  Run:  python -m benchmarks.bench_load"""
import os
import tempfile

from benchmarks.bench_utils import make_expenses, measure, print_table, save_csv
from spendsmart.ds.bst import BST
from spendsmart.manager import ExpenseManager
from spendsmart.storage import Storage


def build_db(folder, n, date_mode):
    path = os.path.join(folder, f"{date_mode}_{n}.db")
    storage = Storage(path)
    with storage._conn:  # one transaction: much faster for test data
        storage._conn.executemany(
            "INSERT INTO expenses VALUES (?, ?, ?, ?, ?)",
            ((e.id, e.amount, e.category, e.date.isoformat(), e.description)
             for e in make_expenses(n, date_mode)),
        )
    storage.close()
    return path


def load(path):
    storage = Storage(path)
    ExpenseManager(storage)
    storage.close()


def insert_one_by_one(items):
    tree = BST()
    for e in items:
        tree.insert(e.date, e)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        for mode in ("sorted", "random"):
            results = measure(lambda n: build_db(folder, n, mode), load, repeats=3)
            print_table(f"startup load, {mode} dates (expect about x2)", results)
            save_csv(f"load_{mode}", results)

    # For comparison: only the BST step, done the naive way, with sorted dates.
    naive = measure(lambda n: make_expenses(n, "sorted"), insert_one_by_one,
                    sizes=[1000, 2000, 4000, 8000], repeats=1)
    print_table("BST inserts in date order (expect about x4)", naive)
