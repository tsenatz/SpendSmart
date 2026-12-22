from datetime import date

import pytest

from spendsmart.manager import ExpenseManager
from spendsmart.storage import Storage


def assert_in_sync(manager):
    """Verify the sync invariant and shared Expense references across all 3 structures."""
    list_items = list(manager.expenses)
    bst_items = manager.by_date.in_order()

    assert len(manager.expenses) == len(manager.by_date)
    assert len(list_items) == len(bst_items)

    cat_items = []
    for cat in manager.by_category.keys():
        bucket = manager.by_category.get(cat)
        assert bucket is not None and len(bucket) > 0
        for exp in bucket:
            assert exp.category == cat
            cat_items.append(exp)

    assert len(cat_items) == len(list_items)

    # Every structure must hold references to the exact same Expense objects (no copies)
    for exp in list_items:
        assert any(b is exp for b in bst_items)
        assert any(c is exp for c in cat_items)


def _seed_manager():
    m = ExpenseManager()
    m.add_expense(50, " food ", date(2026, 11, 1), "Lunch at cafe")
    m.add_expense(800, "Transport", date(2026, 11, 3), "Monthly taxi pass")
    m.add_expense(200, "FOOD", date(2026, 11, 3), "Dinner with friends")
    m.add_expense(1000, "Rent", date(2026, 12, 1), "December rent")
    m.add_expense(35.5, "Entertainment", date(2026, 11, 20), "Cinema ticket")
    assert_in_sync(m)
    return m


def test_empty_manager_queries_and_sync():
    m = ExpenseManager()
    assert_in_sync(m)
    assert m.highest_expense() is None
    assert m.lowest_expense() is None
    assert m.category_total("Food") == 0.0
    assert m.monthly_total(2026, 11) == 0
    assert m.sorted_by("amount") == []
    assert m.search("lunch") == []


def test_add_expense_normalizes_categories_and_assigns_sequential_ids():
    m = _seed_manager()
    ids = [e.id for e in m.expenses]
    assert ids == [1, 2, 3, 4, 5]
    assert m.expenses.get(0).category == "Food"
    assert m.expenses.get(2).category == "Food"
    assert abs(m.category_total("  fOoD ") - 250.0) < 0.001


def test_add_expense_zero_amount_and_validation_errors():
    m = ExpenseManager()
    free = m.add_expense(0, "Misc", date(2026, 11, 1))
    assert free.amount == 0.0
    assert free.description == ""
    assert_in_sync(m)

    with pytest.raises(ValueError):
        m.add_expense(-5, "Food", date(2026, 11, 1))
    with pytest.raises(ValueError):
        m.add_expense(True, "Food", date(2026, 11, 1))
    with pytest.raises(ValueError):
        m.add_expense("10", "Food", date(2026, 11, 1))
    with pytest.raises(ValueError):
        m.add_expense(10, "   ", date(2026, 11, 1))
    with pytest.raises(ValueError):
        m.add_expense(10, 123, date(2026, 11, 1))
    with pytest.raises(TypeError):
        m.add_expense(10, "Food", "2026-11-01")
    with pytest.raises(TypeError):
        m.add_expense(10, "Food", date(2026, 11, 1), description=99)

    assert len(m.expenses) == 1
    assert_in_sync(m)


def test_delete_expense_keeps_sync_and_never_reuses_ids():
    m = _seed_manager()

    assert m.delete_expense(999) is False
    assert_in_sync(m)

    # Delete the only Entertainment expense -> category bucket is cleaned up too
    assert m.delete_expense(5) is True
    assert m.by_category.contains("Entertainment") is False
    assert m.category_total("Entertainment") == 0.0
    assert m.delete_expense(5) is False
    assert_in_sync(m)

    # Delete one of two expenses sharing 2026-11-03 -> the other stays
    assert m.delete_expense(2) is True
    assert abs(m.monthly_total(2026, 11) - 250.0) < 0.001
    assert_in_sync(m)

    # IDs are never reused
    added = m.add_expense(15.0, "Food", date(2026, 11, 5), "Coffee")
    assert added.id == 6
    assert_in_sync(m)


def test_edit_expense_amount_description_category_and_date():
    m = _seed_manager()

    assert m.edit_expense(999, amount=10) is None

    # Edit amount + description in place (shared object updates everywhere)
    updated = m.edit_expense(1, amount=75.25, description="Brunch")
    assert updated.id == 1
    assert updated.amount == 75.25
    assert updated.description == "Brunch"
    assert abs(m.category_total("Food") - 275.25) < 0.001
    assert m.search("brunch") == [updated]
    assert m.search("lunch") == []
    assert_in_sync(m)

    # Edit category (old category bucket stays if non-empty, or deletes if emptied)
    m.edit_expense(4, category=" housing ")
    assert m.by_category.contains("Rent") is False
    assert m.category_total("Rent") == 0.0
    assert abs(m.category_total("Housing") - 1000.0) < 0.001
    assert_in_sync(m)

    # Edit date across months (moves between BST nodes)
    m.edit_expense(2, date=date(2026, 12, 5), amount=900)
    assert abs(m.monthly_total(2026, 11) - 310.75) < 0.001
    assert abs(m.monthly_total(2026, 12) - 1900.0) < 0.001
    assert_in_sync(m)

    # Editing to the same normalized category & same date stays consistent
    m.edit_expense(1, category="FOOD", date=date(2026, 11, 1))
    assert_in_sync(m)


def test_edit_expense_validation_is_atomic():
    m = _seed_manager()

    with pytest.raises(ValueError):
        m.edit_expense(1, unknown_field=123)
    with pytest.raises(ValueError):
        m.edit_expense(1, amount=999, category="   ")
    with pytest.raises(TypeError):
        m.edit_expense(1, amount=999, date="2026-11-01")
    with pytest.raises(TypeError):
        m.edit_expense(1, amount=999, description=None)

    # None of the failed edits above may partially mutate expense #1
    exp1 = m.expenses.get(0)
    assert exp1.amount == 50.0
    assert exp1.category == "Food"
    assert exp1.date == date(2026, 11, 1)
    assert exp1.description == "Lunch at cafe"
    assert_in_sync(m)


def test_monthly_total_month_boundaries_and_validation():
    m = ExpenseManager()
    m.add_expense(10.0, "Food", date(2024, 1, 31), "Jan end")
    m.add_expense(20.0, "Food", date(2024, 2, 1), "Feb start")
    m.add_expense(30.0, "Food", date(2024, 2, 29), "Leap day")
    m.add_expense(40.0, "Food", date(2024, 3, 1), "Mar start")
    assert_in_sync(m)

    assert abs(m.monthly_total(2024, 1) - 10.0) < 0.001
    assert abs(m.monthly_total(2024, 2) - 50.0) < 0.001
    assert abs(m.monthly_total(2024, 3) - 40.0) < 0.001
    assert m.monthly_total(2024, 4) == 0

    with pytest.raises(ValueError):
        m.monthly_total(0, 1)
    with pytest.raises(ValueError):
        m.monthly_total(True, 1)
    with pytest.raises(ValueError):
        m.monthly_total(2024, 0)
    with pytest.raises(ValueError):
        m.monthly_total(2024, 13)
    with pytest.raises(ValueError):
        m.monthly_total(2024, False)


def test_category_total_validation():
    m = _seed_manager()
    with pytest.raises(ValueError):
        m.category_total("")
    with pytest.raises(ValueError):
        m.category_total("   ")
    with pytest.raises(ValueError):
        m.category_total(123)


def test_highest_lowest_sorted_by_and_search():
    m = _seed_manager()

    assert m.highest_expense().id == 4
    assert m.lowest_expense().id == 5

    # Tie on highest returns the first entered expense
    m.add_expense(1000.0, "Bonus", date(2026, 12, 2), "Second 1000")
    assert m.highest_expense().id == 4

    assert [e.id for e in m.sorted_by("amount")] == [5, 1, 3, 2, 4, 6]
    assert [e.id for e in m.sorted_by("date")] == [1, 2, 3, 5, 4, 6]
    assert [e.id for e in m.sorted_by("category")] == [6, 5, 1, 3, 4, 2]

    with pytest.raises(ValueError):
        m.sorted_by("id")

    assert [e.id for e in m.search("TICKET")] == [5]
    assert m.search("   ") == []
    assert_in_sync(m)


# ---------- with storage ----------

def test_rejected_or_missing_changes_are_not_saved(tmp_path):
    path = str(tmp_path / "m.db")
    m = ExpenseManager(Storage(path))
    m.add_expense(10, "Food", date(2026, 1, 1), "keep")

    with pytest.raises(ValueError):
        m.add_expense(-1, "Food", date(2026, 1, 1))
    with pytest.raises(ValueError):
        m.edit_expense(1, amount=20, category="  ")
    assert m.edit_expense(99, amount=20) is None
    assert m.delete_expense(99) is False

    assert ExpenseManager(Storage(path)).all_expenses() == m.all_expenses()


def test_loaded_manager_can_edit_and_delete_shared_dates(tmp_path):
    path = str(tmp_path / "m.db")
    first = ExpenseManager(Storage(path))
    for amount in (1, 2, 3):
        first.add_expense(amount, "Food", date(2026, 1, 1))

    m = ExpenseManager(Storage(path))
    m.delete_expense(2)
    m.edit_expense(3, date=date(2026, 2, 1))
    assert_in_sync(m)
    assert m.monthly_total(2026, 1) == 1.0
    assert m.monthly_total(2026, 2) == 3.0