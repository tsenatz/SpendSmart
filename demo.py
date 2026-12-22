import os
import random
import time
from datetime import date, timedelta

from spendsmart.manager import ExpenseManager
from spendsmart.storage import Storage

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spendsmart.db")

# (amount in ETB, category, date, description)
SAMPLE = [
    (120.00, "Food", date(2026, 11, 2), "lunch at campus cafe"),
    (150.00, "Transport", date(2026, 11, 3), "taxi to class"),
    (85.50, "Food", date(2026, 11, 3), "coffee and bread"),
    (4500.00, "Rent", date(2026, 11, 5), "november rent"),
    (60.00, "Transport", date(2026, 11, 7), "bus tickets"),
    (240.00, "Entertainment", date(2026, 11, 9), "cinema with friends"),
    (310.00, "Food", date(2026, 11, 12), "lunch and groceries"),
    (95.00, "Health", date(2026, 11, 14), "pharmacy"),
    (1800.00, "Shopping", date(2026, 11, 16), "new shoes"),
    (70.00, "Transport", date(2026, 11, 18), "taxi home"),
    (130.00, "Food", date(2026, 11, 21), "dinner with family"),
    (55.00, "Entertainment", date(2026, 11, 25), "music subscription"),
    (180.00, "Food", date(2026, 11, 28), "weekly groceries"),
    (4500.00, "Rent", date(2026, 12, 5), "december rent"),
    (110.00, "Food", date(2026, 12, 6), "lunch"),
    (65.00, "Transport", date(2026, 12, 6), "bus tickets"),
    (420.00, "Health", date(2026, 12, 10), "dentist visit"),
    (260.00, "Entertainment", date(2026, 12, 13), "concert ticket"),
    (140.00, "Food", date(2026, 12, 15), "coffee with team"),
    (900.00, "Shopping", date(2026, 12, 19), "winter jacket"),
]
CATEGORIES = ["Food", "Transport", "Rent", "Entertainment", "Health", "Shopping"]


def show(title, expenses, limit=None):
    print(f"\n{title}")
    for e in list(expenses)[:limit]:
        print(f"  #{e.id:<3} {e.date}  {e.category:<13} {e.amount:>9.2f}  {e.description}")


def try_add(manager, label, *args):
    try:
        manager.add_expense(*args)
        print(f"  {label}: accepted")
    except (ValueError, TypeError) as err:
        print(f"  {label}: rejected -> {err}")


def timed(label, fn):
    start = time.perf_counter()
    fn()
    print(f"  {label:<28} {(time.perf_counter() - start) * 1000:8.2f} ms")


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    storage = Storage(DB_PATH)
    reloaded = None
    try:
        m = ExpenseManager(storage)

        print("1. FUNCTIONAL DEMONSTRATION (20 realistic expenses, 2 months)")
        added = [m.add_expense(*row) for row in SAMPLE]
        print(f"  Added {len(m.expenses)} expenses (persisted to SQLite)")

        print("\n2. Totals")
        for name in CATEGORIES:
            print(f"  {name:<14} {m.category_total(name):>9.2f}")
        print(f"  November total {m.monthly_total(2026, 11):>9.2f}   (BST range query)")
        print(f"  December total {m.monthly_total(2026, 12):>9.2f}")

        print("\n3. Highest and lowest")
        hi, lo = m.highest_expense(), m.lowest_expense()
        print(f"  Highest: {hi.description} ({hi.amount})   Lowest: {lo.description} ({lo.amount})")

        print("\n4. Sorted views and search")
        show("Top of the list sorted by amount", m.sorted_by("amount"), 5)
        show("Top of the list sorted by date", m.sorted_by("date"), 5)
        show("Search 'lunch'", m.search("lunch"))
        show("Search 'TAXI' (case-insensitive)", m.search("TAXI"))

        print("\n5. Edit and delete keep everything in sync")
        taxi, shoes = added[1], added[8]
        nov, dec = m.monthly_total(2026, 11), m.monthly_total(2026, 12)
        m.edit_expense(taxi.id, date=date(2026, 12, 20), amount=200)
        print(f"  Moved the taxi expense to December: November {nov:.2f} -> {m.monthly_total(2026, 11):.2f}, "
              f"December {dec:.2f} -> {m.monthly_total(2026, 12):.2f}")
        m.delete_expense(shoes.id)
        print(f"  Deleted the shoes: Shopping total is now {m.category_total('Shopping'):.2f}")
        print(f"  Sizes - list: {len(m.expenses)} | BST: {len(m.by_date)} | categories: {len(m.by_category)}")

        print("\n6. Invalid input is rejected")
        try_add(m, "negative amount", -50, "Food", date(2026, 11, 2), "bad")
        try_add(m, "date as text    ", 50, "Food", "2026-11-02", "bad")
        try_add(m, "empty category  ", 50, "   ", date(2026, 11, 2), "bad")
        print(f"  Expenses after the bad attempts: {len(m.expenses)} (unchanged)")

        print("\n7. Persistence check (reloading from SQLite into balanced BST)")
        storage.close()
        reloaded = ExpenseManager(Storage(DB_PATH))
        print(f"  Reloaded {len(reloaded)} expenses | Nov: {reloaded.monthly_total(2026, 11):.2f} | "
              f"Dec: {reloaded.monthly_total(2026, 12):.2f}")
    finally:
        if reloaded is not None:
            reloaded._storage.close()
        else:
            storage.close()
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)

    print("\n8. SCALE: the same operations on 2,000 expenses")
    rng = random.Random(1)
    big = ExpenseManager()
    start = date(2025, 1, 1)
    t0 = time.perf_counter()
    for _ in range(2000):
        big.add_expense(round(rng.uniform(10, 2000), 2), rng.choice(CATEGORIES),
                        start + timedelta(days=rng.randint(0, 700)),
                        rng.choice(["lunch", "taxi", "coffee", "rent", "cinema", "bus"]))
    print(f"  Added 2,000 expenses in {(time.perf_counter() - t0) * 1000:.0f} ms")
    timed("monthly_total (BST)", lambda: big.monthly_total(2026, 3))
    timed("category_total (hash table)", lambda: big.category_total("Food"))
    timed("highest_expense", big.highest_expense)
    timed("search 'lunch'", lambda: big.search("lunch"))
    timed("sorted_by amount", lambda: big.sorted_by("amount"))
    print(f"  Sizes - list: {len(big.expenses)} | BST: {len(big.by_date)} | categories: {len(big.by_category)}")


if __name__ == "__main__":
    main()
