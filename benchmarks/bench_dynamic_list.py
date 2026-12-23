"""Benchmarks for DynamicList: append, get, remove_at(0), and memory cost of doubling.

Run:  python -m benchmarks.bench_dynamic_list
"""
import sys

from benchmarks.bench_utils import SIZES, measure, print_table, save_csv
from spendsmart.ds.dynamic_list import DynamicList

# Just before and just after the array doubles
MEMORY_SIZES = [1024, 1025, 4096, 4097, 16384, 16385]


def build_list(n):
    """Return a DynamicList holding n items."""
    items = DynamicList()
    for i in range(n):
        items.append(i)
    return items


def get_middle(items):
    """Read the middle item by index: O(1) direct array access."""
    items.get(len(items) // 2)


def remove_first(items):
    """Remove the first item: every other item shifts one place left."""
    items.remove_at(0)


def print_memory_table():
    """Show how many slots are reserved but unused. Sizes are for the backing
    array only, not the stored items."""
    print("\nMemory cost of doubling")
    print("%8s %10s %8s %10s %10s" % ("n", "capacity", "unused", "unused %", "array KB"))
    for n in MEMORY_SIZES:
        items = build_list(n)
        capacity = items._capacity
        unused = capacity - len(items)
        print("%8d %10d %8d %9.1f%% %10.1f"
              % (n, capacity, unused, 100 * unused / capacity,
                 sys.getsizeof(items._data) / 1024))


def run_all():
    """Run all DynamicList benchmarks, print tables, and save CSV outputs."""
    # build returns n itself, so the timed part is the n appends (including every grow)
    append = measure(build=lambda n: n, op=build_list, sizes=SIZES)
    print_table("append x n, total time (expect ~x2 = O(1) amortized per append)", append)
    save_csv("dynamic_list_append", append)

    # get does not change the list; repeat many times per sample for accurate sub-ms timing
    get = measure(build=build_list, op=get_middle, sizes=SIZES, calls=1000)
    print_table("get(n // 2), one call (expect ~x1 = O(1))", get)
    save_csv("dynamic_list_get", get)

    # removing changes the list, so build a fresh one before every repeat
    remove = measure(build=build_list, op=remove_first, sizes=SIZES, fresh=True, calls=10)
    print_table("remove_at(0), one call (expect ~x2 = O(n))", remove)
    save_csv("dynamic_list_remove_first", remove)

    print_memory_table()


if __name__ == "__main__":
    run_all()
