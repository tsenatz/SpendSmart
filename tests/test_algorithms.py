# TODO (owners): sort empty / single / duplicates (stability), already sorted

from datetime import date
import pytest

from spendsmart.models.expense import Expense
from spendsmart.algorithms.searching import search_by_keyword
from spendsmart.algorithms.aggregation import (
    category_totals,
    find_max,
    find_min,
    total_amount,
)


class _StubHashTable:
    """Minimal HashTable stub matching HashTable's public interface for unit tests."""

    def __init__(self):
        self._items = []

    def put(self, key, value):
        for pair in self._items:
            if pair[0] == key:
                pair[1] = value
                return
        self._items.append([key, value])

    def get(self, key):
        for pair in self._items:
            if pair[0] == key:
                return pair[1]
        return None

    def contains(self, key):
        return any(pair[0] == key for pair in self._items)

    def keys(self):
        return [pair[0] for pair in self._items]

    def __len__(self):
        return len(self._items)


def _sample_expenses():
    return [
        Expense(1, 12.50, "Food", date(2026, 10, 1), "Morning Coffee"),
        Expense(2, 120.00, "Rent", date(2026, 10, 2), "Monthly dorm rent"),
        Expense(3, 8.75, "Transport", date(2026, 10, 3), "Bus ticket"),
        Expense(4, 15.25, "Food", date(2026, 10, 4), "coffee and pastry"),
        Expense(5, 120.00, "Entertainment", date(2026, 10, 5), "Concert Ticket"),
    ]


# --- search_by_keyword tests ---

def test_search_empty_iterable():
    assert search_by_keyword([], "coffee") == []
    assert search_by_keyword((x for x in []), "coffee") == []


def test_search_no_match():
    expenses = _sample_expenses()
    assert search_by_keyword(expenses, "groceries") == []


def test_search_case_insensitive_and_preserves_order():
    expenses = _sample_expenses()
    results = search_by_keyword(expenses, "COFFEE")
    assert [e.id for e in results] == [1, 4]


def test_search_partial_substring_and_generator():
    expenses = _sample_expenses()
    results = search_by_keyword((e for e in expenses), "tick")
    assert [e.id for e in results] == [3, 5]


def test_search_none_keyword_or_empty_description():
    expenses = [
        Expense(1, 5.0, "Misc", date(2026, 10, 1), ""),
        Expense(2, 10.0, "Food", date(2026, 10, 2), "Lunch"),
    ]
    assert search_by_keyword(expenses, None) == []
    assert search_by_keyword(expenses, "lunch") == [expenses[1]]


def test_search_substring_boundaries_and_backtracking():
    expenses = [
        Expense(1, 3.0, "Misc", date(2026, 10, 1), "Tea"),
        Expense(2, 4.0, "Misc", date(2026, 10, 2), "aaab"),
        Expense(3, 5.0, "Food", date(2026, 10, 3), "Snack bar"),
    ]
    assert search_by_keyword(expenses, "long keyword") == []
    assert [e.id for e in search_by_keyword(expenses, "aab")] == [2]
    assert [e.id for e in search_by_keyword(expenses, "bar")] == [3]
    assert [e.id for e in search_by_keyword(expenses, "")] == [1, 2, 3]


# --- find_max and find_min tests ---

def test_find_max_and_min_empty():
    assert find_max([]) is None
    assert find_min([]) is None
    assert find_max((x for x in [])) is None
    assert find_min((x for x in [])) is None


def test_find_max_and_min_single_element():
    only = Expense(1, 42.0, "Food", date(2026, 10, 1), "Dinner")
    assert find_max([only]) is only
    assert find_min([only]) is only


def test_find_max_and_min_multiple_and_ties():
    expenses = _sample_expenses()
    # Tie on max (120.00 at id=2 and id=5) should return the first occurrence (id=2)
    highest = find_max(expenses)
    lowest = find_min(expenses)
    assert highest is expenses[1]
    assert lowest is expenses[2]

    # Tie on min should also return the first occurrence
    tied_min = [
        Expense(10, 5.0, "Food", date(2026, 10, 1), "Tea"),
        Expense(11, 5.0, "Food", date(2026, 10, 2), "Water"),
    ]
    assert find_min(tied_min) is tied_min[0]


def test_find_max_and_min_custom_key_and_generator():
    expenses = _sample_expenses()
    latest = find_max((e for e in expenses), key=lambda e: e.date)
    earliest = find_min((e for e in expenses), key=lambda e: e.date)
    assert latest is expenses[4]
    assert earliest is expenses[0]


def test_find_max_and_min_negative_values():
    items = [
        Expense(1, -10.0, "Adjustment", date(2026, 10, 1), "Refund"),
        Expense(2, -25.0, "Adjustment", date(2026, 10, 2), "Chargeback"),
    ]
    assert find_max(items) is items[0]
    assert find_min(items) is items[1]


# --- total_amount tests ---

def test_total_amount_empty_and_single():
    assert total_amount([]) == 0
    assert total_amount((x for x in [])) == 0
    assert total_amount([Expense(1, 19.99, "Food", date(2026, 10, 1), "Meal")]) == pytest.approx(19.99)


def test_total_amount_multiple():
    expenses = _sample_expenses()
    assert total_amount(expenses) == pytest.approx(276.50)
    assert total_amount((e for e in expenses)) == pytest.approx(276.50)


# --- category_totals tests ---

def test_category_totals_empty():
    ht = _StubHashTable()
    returned = category_totals([], ht)
    assert returned is ht
    assert len(ht) == 0


def test_category_totals_groups_and_sums():
    ht = _StubHashTable()
    expenses = _sample_expenses()
    category_totals((e for e in expenses), ht)

    assert len(ht) == 4
    assert ht.get("Food") == pytest.approx(27.75)
    assert ht.get("Rent") == pytest.approx(120.00)
    assert ht.get("Transport") == pytest.approx(8.75)
    assert ht.get("Entertainment") == pytest.approx(120.00)
    assert ht.get("Missing") is None


def test_category_totals_accumulates_into_existing_table():
    ht = _StubHashTable()
    ht.put("Food", 10.0)
    expenses = [
        Expense(1, 5.5, "Food", date(2026, 10, 1), "Snack"),
        Expense(2, 20.0, "Transport", date(2026, 10, 2), "Taxi"),
    ]
    category_totals(expenses, ht)
    assert ht.get("Food") == pytest.approx(15.5)
    assert ht.get("Transport") == pytest.approx(20.0)
