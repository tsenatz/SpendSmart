from datetime import date
from spendsmart.models.expense import Expense


def test_expense_fields():
    e = Expense(1, 50.0, "Food", date(2026, 11, 1), "lunch")
    assert e.amount == 50.0 and e.category == "Food"
