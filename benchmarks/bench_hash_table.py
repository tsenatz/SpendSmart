"""Benchmarks for HashTable: put/get/delete scaling, load factor, and worst-case collisions."""

import csv
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from benchmarks.bench_utils import SIZES, measure, print_table, save_csv
from spendsmart.ds.hash_table import HashTable

BAD_HASH_SIZES = [500, 1000, 2000, 4000, 8000]
SAMPLE_SIZE = 250
GET_CALLS = 4


class BadHashTable(HashTable):
    """Test-only subclass whose hash puts every key into bucket 0 (worst case O(n))."""

    def _hash(self, key):
        if not isinstance(key, str):
            raise TypeError("Key must be a string")
        return 0


class NoResizeHashTable(HashTable):
    """Test-only subclass that keeps capacity fixed so load factor grows unbounded."""

    def _resize(self):
        return


def make_keys(n):
    """Generate n deterministic unique string keys."""
    return [f"cat_{i}" for i in range(n)]


def build_populated(n, table_cls=HashTable, sample_size=SAMPLE_SIZE):
    """Build a populated hash table and pick evenly spaced keys to look up or delete."""
    keys = make_keys(n)
    table = table_cls()
    for i, key in enumerate(keys):
        table.put(key, i)

    count = min(n, sample_size)
    sample_keys = [keys[(i * n) // count] for i in range(count)]
    return table, sample_keys


def insert_all(keys, table_cls=HashTable):
    """Insert every key into a fresh hash table instance."""
    table = table_cls()
    for i, key in enumerate(keys):
        table.put(key, i)
    return table


def lookup_sample(data):
    """Look up every key in the preselected sample."""
    table, sample_keys = data
    for key in sample_keys:
        table.get(key)


def delete_sample(data):
    """Delete every key in the preselected sample (in reverse to avoid head-only hits)."""
    table, sample_keys = data
    for key in reversed(sample_keys):
        table.delete(key)


def collect_load_factor_stats(sizes=SIZES):
    """Inspect capacity, load factor, and bucket chain lengths for each n."""
    rows = []
    for n in sizes:
        table, _ = build_populated(n, HashTable)
        nonempty_lengths = [len(bucket) for bucket in table.buckets if bucket]
        max_chain = max(nonempty_lengths) if nonempty_lengths else 0
        avg_chain = sum(nonempty_lengths) / len(nonempty_lengths) if nonempty_lengths else 0.0
        rows.append(
            (n, table.capacity, table.size / table.capacity, max_chain, avg_chain)
        )
    return rows


def print_load_factor_table(rows):
    """Print load factor and chain-length statistics."""
    print("\nHashTable load factor & bucket chains (resizes when size/capacity > 0.75)")
    print("%8s %10s %12s %10s %12s" % ("n", "capacity", "load_factor", "max_chain", "avg_chain"))
    for n, capacity, load_factor, max_chain, avg_chain in rows:
        print("%8d %10d %12.4f %10d %12.4f" % (n, capacity, load_factor, max_chain, avg_chain))


def save_load_factor_csv(rows):
    """Save load factor metrics to benchmarks/results/hash_table_load_factor.csv."""
    folder = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "hash_table_load_factor.csv")
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "capacity", "load_factor", "max_chain", "avg_nonempty_chain"])
        writer.writerows(rows)
    return path


def run_all():
    """Run all HashTable benchmarks, print tables, and save CSV outputs."""
    # 1. Normal HashTable: put (total for n inserts -> expect ~x2, i.e. O(1) amortized)
    put_normal = measure(
        build=make_keys,
        op=lambda keys: insert_all(keys, HashTable),
        sizes=SIZES,
    )
    print_table("HashTable.put x n (normal hash, expect ~x2 = O(n) total / O(1) amortized)", put_normal)
    save_csv("hash_table_put_normal", put_normal)

    # 2. Normal HashTable: get (fixed 500 lookups -> expect ~x1 = O(1) per lookup)
    get_normal = measure(
        build=lambda n: build_populated(n, HashTable),
        op=lookup_sample,
        sizes=SIZES,
        calls=GET_CALLS,
    )
    print_table(f"HashTable.get x {SAMPLE_SIZE} (normal hash, expect ~x1 = O(1) per get)", get_normal)
    save_csv("hash_table_get_normal", get_normal)

    # 3. Normal HashTable: delete (fresh table per repeat, fixed 500 deletes -> expect ~x1 = O(1) per delete)
    delete_normal = measure(
        build=lambda n: build_populated(n, HashTable),
        op=delete_sample,
        sizes=SIZES,
        fresh=True,
    )
    print_table(f"HashTable.delete x {SAMPLE_SIZE} (normal hash, expect ~x1 = O(1) per delete)", delete_normal)
    save_csv("hash_table_delete_normal", delete_normal)

    # 4. Load factor & resizing effect
    lf_rows = collect_load_factor_stats(SIZES)
    print_load_factor_table(lf_rows)
    save_load_factor_csv(lf_rows)

    get_no_resize = measure(
        build=lambda n: build_populated(n, NoResizeHashTable),
        op=lookup_sample,
        sizes=BAD_HASH_SIZES,
        calls=GET_CALLS,
    )
    print_table(
        f"NoResizeHashTable.get x {SAMPLE_SIZE} (fixed capacity=8, expect ~x2 = O(n) per get)",
        get_no_resize,
    )
    save_csv("hash_table_get_no_resize", get_no_resize)

    # 5. Deliberately bad hash: all keys collide into bucket 0 -> worst case O(n)
    put_bad = measure(
        build=make_keys,
        op=lambda keys: insert_all(keys, BadHashTable),
        sizes=BAD_HASH_SIZES,
    )
    print_table("BadHashTable.put x n (all keys in bucket 0, expect ~x4 = O(n^2) total)", put_bad)
    save_csv("hash_table_put_bad_hash", put_bad)

    get_bad = measure(
        build=lambda n: build_populated(n, BadHashTable),
        op=lookup_sample,
        sizes=BAD_HASH_SIZES,
        calls=GET_CALLS,
    )
    print_table(
        f"BadHashTable.get x {SAMPLE_SIZE} (all keys in bucket 0, expect ~x2 = O(n) per get)",
        get_bad,
    )
    save_csv("hash_table_get_bad_hash", get_bad)

    delete_bad = measure(
        build=lambda n: build_populated(n, BadHashTable),
        op=delete_sample,
        sizes=BAD_HASH_SIZES,
        fresh=True,
    )
    print_table(
        f"BadHashTable.delete x {SAMPLE_SIZE} (all keys in bucket 0, expect ~x2 = O(n) per delete)",
        delete_bad,
    )
    save_csv("hash_table_delete_bad_hash", delete_bad)


if __name__ == "__main__":
    run_all()
