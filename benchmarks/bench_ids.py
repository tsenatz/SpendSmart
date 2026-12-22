"""Run it TWICE with the same sizes, once for each version of manager.py:
    python -m benchmarks.bench_ids before     (old manager: scans the list to find an id)
    python -m benchmarks.bench_ids after      (new manager: looks the id up in a hash table)
Then compare the two sets of tables (and the saved CSV files) in the report.
"""
import sys

from benchmarks.bench_utils import fill_manager, measure, print_table, save_csv

SIZES = [1000, 2000, 4000, 8000, 16000]


def edit_middle(manager):
    """Edit the amount of the expense in the middle (ids are 1..n)."""
    manager.edit_expense(len(manager.expenses) // 2, amount=123.0)


def delete_middle(manager):
    """Delete the expense in the middle."""
    manager.delete_expense(len(manager.expenses) // 2)


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "run"

    edit = measure(build=fill_manager, op=edit_middle, sizes=SIZES, calls=20)
    print_table("edit_expense, middle id (%s)" % label, edit)
    save_csv("edit_" + label, edit)

    # delete changes the data, so build a fresh manager before every repeat
    delete = measure(build=fill_manager, op=delete_middle, sizes=SIZES, repeats=3, fresh=True)
    print_table("delete_expense, middle id (%s)" % label, delete)
    save_csv("delete_" + label, delete)


if __name__ == "__main__":
    main()