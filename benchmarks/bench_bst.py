"""Benchmarks for BST: random vs sorted insert, and range_query vs a full list scan."""

from datetime import timedelta

from benchmarks.bench_utils import SIZES, START, make_expenses, measure, print_table, save_csv
from spendsmart.ds.bst import BST

# A 31-day window in the middle of the random date range
LOW = START + timedelta(days=18000)
HIGH = LOW + timedelta(days=30)


def insert_all(expenses):
    """Insert every expense into a fresh BST, keyed by date."""
    tree = BST()
    for e in expenses:
        tree.insert(e.date, e)
    return tree


def make_sorted(n):
    """Expenses whose dates only increase, so the tree becomes one long chain."""
    return make_expenses(n, date_mode="sorted")


def build_query_data(n):
    """Build the list and a BST from the same data, and check both give the same answer."""
    expenses = make_expenses(n)
    tree = insert_all(expenses)

    from_tree = sorted(e.id for e in tree.range_query(LOW, HIGH))
    from_scan = sorted(e.id for e in scan_list(expenses))
    assert from_tree == from_scan, "range_query and list scan disagree at n=%d" % n

    return expenses, tree


def scan_list(expenses):
    """Check every expense in the list: O(n)."""
    return [e for e in expenses if LOW <= e.date <= HIGH]


def run_all():
    """Run all BST benchmarks, print tables, and save CSV outputs."""
    # 1. Random dates: n inserts, each about O(log n)
    random_insert = measure(build=make_expenses, op=insert_all, sizes=SIZES)
    print_table("BST total insert, random dates (expect a bit over x2 = O(n log n))", random_insert)
    save_csv("bst_insert_random", random_insert)

    # 2. range_query on a random-date tree: O(height + k), k = number of matches
    query_tree = measure(
        build=build_query_data,
        op=lambda data: data[1].range_query(LOW, HIGH),
        sizes=SIZES,
        calls=100,
    )
    print_table("BST.range_query, 31 days (expect O(log n + k); k grows with n)", query_tree)
    save_csv("bst_range_query", query_tree)

    # 3. The same question answered by scanning the whole list
    query_scan = measure(
        build=build_query_data,
        op=lambda data: scan_list(data[0]),
        sizes=SIZES,
        calls=10,
    )
    print_table("Full list scan, 31 days (expect ~x2 = O(n))", query_scan)
    save_csv("bst_range_list_scan", query_scan)

    # 4. Sorted dates: the slowest test, so it runs last and only once per size
    print("\nRunning sorted-date inserts (this can take a few minutes)...", flush=True)
    sorted_insert = measure(build=make_sorted, op=insert_all, sizes=SIZES, repeats=1)
    print_table("BST total insert, sorted dates (expect ~x4 = O(n^2))", sorted_insert)
    save_csv("bst_insert_sorted", sorted_insert)


if __name__ == "__main__":
    run_all()