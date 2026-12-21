import csv
import os
import random
import time
from datetime import date, timedelta

from spendsmart.manager import ExpenseManager
from spendsmart.models.expense import Expense

SIZES = [1000, 2000, 4000, 8000, 16000, 32000]
CATEGORIES = ["Food", "Transport", "Rent", "Entertainment", "Health", "Shopping"]
WORDS = ["lunch", "taxi", "coffee", "rent", "cinema", "bus", "pharmacy", "shoes"]
START = date(1990, 1, 1)


def make_expenses(n, date_mode="random", seed=42):
    """Return a list of n Expense objects with ids 1..n.

    date_mode="random": dates spread over about 100 years (few duplicates).
    date_mode="sorted": n DIFFERENT dates in increasing order (worst case for a BST).
    The same seed always gives the same data, so runs can be compared.
    """
    if date_mode not in ("random", "sorted"):
        raise ValueError("date_mode must be 'random' or 'sorted'")
    rng = random.Random(seed)
    items = []
    for i in range(n):
        if date_mode == "sorted":
            day = START + timedelta(days=i)
        else:
            day = START + timedelta(days=rng.randint(0, 36500))
        items.append(Expense(i + 1, round(rng.uniform(1, 1000), 2),
                             rng.choice(CATEGORIES), day, rng.choice(WORDS)))
    return items


def fill_manager(n, date_mode="random", seed=42):
    """Return an ExpenseManager that already holds n expenses."""
    manager = ExpenseManager()
    for e in make_expenses(n, date_mode, seed):
        manager.add_expense(e.amount, e.category, e.date, e.description)
    return manager


def time_it(fn, repeats=5):
    """Run fn() several times and return the MEDIAN time in seconds."""
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        fn()
        times.append(time.perf_counter() - start)
    times.sort()
    return times[len(times) // 2]


def measure(build, op, sizes=SIZES, repeats=5, fresh=False, calls=1):
    """Time op(data) for every size. Returns a list of (n, seconds_per_call).

    build(n)  creates the data. It is NEVER timed.
    op(data)  is the operation being measured.
    fresh     True = build new data before every repeat (use it for operations
              that change the data, like delete).
    calls     run op this many times per timing and divide (use it for very
              fast operations such as one get).
    """
    results = []
    for n in sizes:
        data = None if fresh else build(n)
        times = []
        for _ in range(repeats):
            if fresh:
                data = build(n)
            start = time.perf_counter()
            for _ in range(calls):
                op(data)
            times.append((time.perf_counter() - start) / calls)
        times.sort()
        results.append((n, times[len(times) // 2]))
    return results


def print_table(label, results):
    """Print n, time in ms, and the ratio to the previous size.
    Doubling rule: ratio ~1 = O(1), ~2 = O(n), a bit over 2 = O(n log n), ~4 = O(n^2)."""
    print("\n" + label)
    print("%8s %12s %8s" % ("n", "time (ms)", "ratio"))
    previous = None
    for n, seconds in results:
        ratio = "-" if not previous else "x%.2f" % (seconds / previous)
        print("%8d %12.4f %8s" % (n, seconds * 1000, ratio))
        previous = seconds


def save_csv(name, results):
    """Save results to benchmarks/results/<name>.csv (for graphs in the report)."""
    folder = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name + ".csv")
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "seconds"])
        writer.writerows(results)
    return path


if __name__ == "__main__":
    # Quick self-test: keyword search should be O(n), so the ratio should be about x2.
    from spendsmart.algorithms.searching import search_by_keyword
    res = measure(build=make_expenses, op=lambda data: search_by_keyword(data, "lunch"), sizes=SIZES[:5])
    print_table("self-test: search_by_keyword (expect about x2 each row)", res)
    print("saved:", save_csv("self_test_search", res))