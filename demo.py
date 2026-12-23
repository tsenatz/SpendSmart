import math
import os
import random
import time
from datetime import date, timedelta

from spendsmart.manager import ExpenseManager
from spendsmart.storage import Storage

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spendsmart.db")
MAIN_CATEGORIES = (
    "Food",
    "Transport",
    "Rent",
    "Entertainment",
    "Health",
    "Shopping",
    "Utilities",
    "Other",
)


def available_categories(manager):
    choices = list(MAIN_CATEGORIES)
    for cat in manager.by_category.keys():
        if cat not in choices:
            choices.append(cat)
    return choices


def show(title, expenses):
    print(f"\n{title}")
    items = list(expenses)
    if not items:
        print("  (no expenses)")
        return
    print(f"  {'ID':<4} {'Date':<12} {'Category':<15} {'Amount':>10}  Description")
    print(f"  {'-' * 4} {'-' * 12} {'-' * 15} {'-' * 10}  {'-' * 20}")
    for e in items:
        print(f"  #{e.id:<3} {e.date}   {e.category:<15} {e.amount:>10.2f}  {e.description}")


def prompt_int(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("  Please enter a valid integer.")


def prompt_amount(prompt, allow_blank=False):
    while True:
        raw = input(prompt).strip()
        if allow_blank and raw == "":
            return None
        try:
            value = float(raw)
        except ValueError:
            print("  Please enter a valid number.")
            continue
        if not math.isfinite(value) or value < 0:
            print("  Amount must be a finite, non-negative number.")
            continue
        return value


def prompt_date(prompt, default=None, allow_blank=False):
    while True:
        raw = input(prompt).strip()
        if raw == "":
            if allow_blank:
                return None
            if default is not None:
                return default
        try:
            return date.fromisoformat(raw)
        except ValueError:
            print("  Please enter a valid date in YYYY-MM-DD format.")


def prompt_category(manager, prompt, allow_blank=False):
    choices = available_categories(manager)
    print("  Categories:")
    for idx, name in enumerate(choices, start=1):
        print(f"    {idx}. {name}")
    while True:
        raw = input(prompt).strip()
        if raw == "":
            if allow_blank:
                return None
            print("  Category cannot be empty.")
            continue
        if raw.isdigit():
            index = int(raw)
            if 1 <= index <= len(choices):
                return choices[index - 1]
            print(f"  Please choose 1-{len(choices)} or enter a custom category name.")
            continue
        return raw


def handle_add(manager):
    print("\n-- Add Expense --")
    amount = prompt_amount("  Amount: ")
    category = prompt_category(manager, "  Category (number or name): ")
    today = date.today()
    expense_date = prompt_date(f"  Date (YYYY-MM-DD) [{today}]: ", default=today)
    description = input("  Description (optional): ").strip()

    expense = manager.add_expense(amount, category, expense_date, description)
    print(f"  Added expense #{expense.id}: {expense.category} - {expense.amount:.2f} on {expense.date}")


def handle_edit(manager):
    print("\n-- Edit Expense --")
    if len(manager) == 0:
        print("  No expenses to edit.")
        return

    expense_id = prompt_int("  Expense ID: ")
    expense = manager.get_expense(expense_id)
    if expense is None:
        print(f"  Expense #{expense_id} not found.")
        return

    print(f"  Editing #{expense.id} ({expense.date}, {expense.category}, {expense.amount:.2f}, '{expense.description}')")
    print("  Press Enter to keep the current value.")

    changes = {}
    new_amount = prompt_amount(f"  Amount [{expense.amount:.2f}]: ", allow_blank=True)
    if new_amount is not None:
        changes["amount"] = new_amount

    new_category = prompt_category(manager, f"  Category (number or name) [{expense.category}]: ", allow_blank=True)
    if new_category is not None:
        changes["category"] = new_category

    new_date = prompt_date(f"  Date [{expense.date}]: ", allow_blank=True)
    if new_date is not None:
        changes["date"] = new_date

    new_desc = input(f"  Description [{expense.description}]: ")
    if new_desc != "":
        changes["description"] = new_desc.strip()

    if not changes:
        print("  No changes made.")
        return

    updated = manager.edit_expense(expense_id, **changes)
    print(f"  Updated #{updated.id}: {updated.date} | {updated.category} | {updated.amount:.2f} | {updated.description}")


def handle_delete(manager):
    print("\n-- Delete Expense --")
    if len(manager) == 0:
        print("  No expenses to delete.")
        return

    expense_id = prompt_int("  Expense ID: ")
    if manager.delete_expense(expense_id):
        print(f"  Deleted expense #{expense_id}.")
    else:
        print(f"  Expense #{expense_id} not found.")


def handle_sort(manager):
    print("\n-- Sort Expenses --")
    if len(manager) == 0:
        print("  No expenses to sort.")
        return

    while True:
        field = input("  Sort by (amount / date / category): ").strip().lower()
        if field in ("amount", "date", "category"):
            show(f"Expenses sorted by {field}", manager.sorted_by(field))
            return
        print("  Please choose 'amount', 'date', or 'category'.")


def handle_search(manager):
    print("\n-- Search Expenses --")
    keyword = input("  Keyword: ").strip()
    if not keyword:
        print("  Keyword cannot be empty.")
        return
    show(f"Search results for '{keyword}'", manager.search(keyword))


def handle_category_total(manager):
    print("\n-- Category Total --")
    category = prompt_category(manager, "  Category (number or name): ")
    total = manager.category_total(category)
    print(f"  Total for '{category.strip().title()}': {total:.2f}")


def handle_monthly_total(manager):
    print("\n-- Monthly Total --")
    while True:
        year = prompt_int("  Year (e.g. 2026): ")
        month = prompt_int("  Month (1-12): ")
        try:
            total = manager.monthly_total(year, month)
            print(f"  Total for {year:04d}-{month:02d}: {total:.2f}")
            return
        except ValueError as exc:
            print(f"  {exc}")


def handle_summary(manager):
    print("\n-- Summary --")
    highest = manager.highest_expense()
    lowest = manager.lowest_expense()
    if highest is None:
        print("  No expenses recorded yet.")
    else:
        print(f"  Highest: #{highest.id} {highest.description or highest.category} ({highest.amount:.2f} on {highest.date})")
        print(f"  Lowest:  #{lowest.id} {lowest.description or lowest.category} ({lowest.amount:.2f} on {lowest.date})")
    print(
        f"  Entries - list: {len(manager.expenses)} | BST: {len(manager.by_date)} "
        f"| categories: {len(manager.by_category)}"
    )


def load_sample_data(manager):
    samples = [
        (50, "Food", date(2026, 11, 1), "lunch"),
        (800, "Transport", date(2026, 11, 3), "taxi"),
        (200, "food", date(2026, 11, 3), "dinner with friends"),
        (1000, "Rent", date(2026, 12, 1), "december rent"),
        (35.5, "Entertainment", date(2026, 11, 20), "cinema"),
    ]
    for amount, category, exp_date, desc in samples:
        manager.add_expense(amount, category, exp_date, desc)
    print(f"  Loaded {len(samples)} sample expenses.")


def print_menu():
    print("\n=== SpendSmart Menu ===")
    print("  1. Add expense")
    print("  2. View all expenses")
    print("  3. Edit expense")
    print("  4. Delete expense")
    print("  5. Sort expenses")
    print("  6. Search by keyword")
    print("  7. Category total")
    print("  8. Monthly total")
    print("  9. Summary (highest, lowest, counts)")
    print(" 10. Load sample expenses")
    print("  0. Exit")


def main():
    manager = ExpenseManager()
    print("Welcome to SpendSmart!")

    actions = {
        "1": handle_add,
        "2": lambda m: show("All expenses (entry order)", m.expenses),
        "3": handle_edit,
        "4": handle_delete,
        "5": handle_sort,
        "6": handle_search,
        "7": handle_category_total,
        "8": handle_monthly_total,
        "9": handle_summary,
        "10": load_sample_data,
    }

    while True:
        print_menu()
        try:
            choice = input("Choose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if choice == "0":
            print("Goodbye!")
            break

        action = actions.get(choice)
        if action is None:
            print("  Invalid option. Please choose 0-10.")
            continue

        try:
            action(manager)
        except (EOFError, KeyboardInterrupt):
            print("\n  Action cancelled.")
        except (ValueError, TypeError) as exc:
            print(f"  Error: {exc}")


if __name__ == "__main__":
    main()
