"""Live demo for the Phase 2 presentation. Run: python demo.py"""
from datetime import date

from spendsmart.manager import ExpenseManager


def show(title, expenses):
    print(f"\n{title}")
    for e in expenses:
        print(f"  #{e.id}  {e.date}  {e.category:<13} {e.amount:>8.2f}  {e.description}")


def main():
    m = ExpenseManager()

    print("1. Adding expenses")
    m.add_expense(50, "Food", date(2026, 11, 1), "lunch")
    m.add_expense(800, "Transport", date(2026, 11, 3), "taxi")
    m.add_expense(200, "food", date(2026, 11, 3), "dinner with friends")   # same date, lowercase category
    m.add_expense(1000, "Rent", date(2026, 12, 1), "december rent")
    m.add_expense(35.5, "Entertainment", date(2026, 11, 20), "cinema")
    show("All expenses (entry order)", m.expenses)

    print("\n2. Totals")
    print("  Food total:       ", m.category_total("Food"))
    print("  November total:   ", m.monthly_total(2026, 11))
    print("  December total:   ", m.monthly_total(2026, 12))

    print("\n3. Highest and lowest")
    print("  Highest:", m.highest_expense().description, m.highest_expense().amount)
    print("  Lowest: ", m.lowest_expense().description, m.lowest_expense().amount)

    print("\n4. Sorted views and search")
    show("Sorted by amount", m.sorted_by("amount"))
    show("Sorted by date", m.sorted_by("date"))
    show("Search 'lunch'", m.search("lunch"))

    print("\n5. Edit: move the taxi expense to December and make it 900")
    m.edit_expense(2, date=date(2026, 12, 5), amount=900)
    print("  November total:", m.monthly_total(2026, 11), "| December total:", m.monthly_total(2026, 12))

    print("\n6. Delete: remove the cinema expense")
    m.delete_expense(5)
    show("Remaining expenses", m.expenses)
    print("  November total:", m.monthly_total(2026, 11))
    print("  Entries - list:", len(m.expenses), "| BST:", len(m.by_date),
          "| categories:", len(m.by_category))


if __name__ == "__main__":
    main()