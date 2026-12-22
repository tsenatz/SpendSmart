import csv
import os
import tracemalloc

from benchmarks.bench_utils  import SIZES, make_expenses
from spendsmart.ds.bst import BST
from spendsmart.ds.dynamic_list import DynamicList
from spendsmart.ds.hash_table import HashTable

""" helper functions to measure different data structure time complexity """
def make_list(data):
    s = DynamicList()
    for e in data:
        s.append(e)
    return s

def make_hash(data):
    s = HashTable()
    for e in data:
        s.put(str(e.id), e)
    return s

def make_bst(data):
    s = BST()
    for e in data:
        s.insert(e.date, e)
    return s

def memory_of(build, data):
    tracemalloc.start()
    structure = build(data)  
    used = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return used

folder = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(folder, exist_ok=True)

for name, build in [("list", make_list), ("hash", make_hash), ("bst", make_bst)]:
    rows = []
    previous = None
    print(f"\n{name}")
    for n in SIZES:
        used = memory_of(build, make_expenses(n))
        ratio = f"x{used / previous:.2f}" if previous else "-"
        print(f"{n:8d} {used / 1024:10.1f} KB {used / n:8.1f} B/item {ratio:>7}")
        rows.append((n, used))
        previous = used
    with open(os.path.join(folder, f"space_{name}.csv"), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "bytes"])
        writer.writerows(rows)
