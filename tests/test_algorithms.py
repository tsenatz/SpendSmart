# TODO (owners): sort empty / single / duplicates (stability), already sorted

from datetime import date

from spendsmart.models.expense import Expense
from spendsmart.ds.dynamic_list import DynamicList
from spendsmart.ds.hash_table import HashTable
from spendsmart.algorithms.searching import search_by_keyword
from spendsmart.algorithms.aggregation import (
    category_totals,
    find_max,
    find_min,
    total_amount,
)


class _NonIndexableIterable:
    """Minimal iterable mimicking DynamicList iteration without indexing."""

    def __init__(self, items):
        self._items = list(items)

    def __iter__(self):
        for item in self._items:
            yield item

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


def test_search_empty_or_blank_keyword_returns_empty():
    expenses = _sample_expenses()
    assert search_by_keyword(expenses, "") == []
    assert search_by_keyword(expenses, "   ") == []
    assert search_by_keyword(expenses, "\t\n") == []
    assert search_by_keyword(expenses, None) == []


def test_search_keyword_at_start_middle_end_and_custom_iterable():
    expenses = _NonIndexableIterable([
        Expense(1, 9.0, "Food", date(2026, 10, 1), "Lunch with team"),
        Expense(2, 11.0, "Food", date(2026, 10, 2), "Team lunch break"),
        Expense(3, 7.5, "Food", date(2026, 10, 3), "Quick LUNCH"),
        Expense(4, 4.0, "Food", date(2026, 10, 4), "Dinner"),
    ])
    results = search_by_keyword(expenses, "lunch")
    assert [e.id for e in results] == [1, 2, 3]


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
    assert search_by_keyword(expenses, "") == []


def test_search_many_matches_triggers_dynamic_array_resize():
    expenses = [
        Expense(i, float(i), "Food", date(2026, 10, 1), f"Coffee #{i}")
        for i in range(1, 12)
    ]
    results = search_by_keyword(expenses, "COFFEE #")
    assert type(results) is list
    assert len(results) == 11
    assert [e.id for e in results] == list(range(1, 12))


def test_search_whitespace_and_ascii_case_folding():
    expenses = [
        Expense(1, 6.0, "Misc", date(2026, 10, 1), "AZ_az-09!"),
        Expense(2, 8.0, "Misc", date(2026, 10, 2), "Other"),
    ]
    assert search_by_keyword(expenses, " \t\n\r\v\f ") == []
    assert [e.id for e in search_by_keyword(expenses, "az_AZ-09!")] == [1]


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


def test_find_max_and_min_negative_and_zero_values():
    items = [
        Expense(1, -10.0, "Adjustment", date(2026, 10, 1), "Refund"),
        Expense(2, 0.0, "Misc", date(2026, 10, 2), "Free sample"),
        Expense(3, -25.0, "Adjustment", date(2026, 10, 3), "Chargeback"),
    ]
    assert find_max(_NonIndexableIterable(items)) is items[1]
    assert find_min(_NonIndexableIterable(items)) is items[2]

    zeros = [
        Expense(10, 0.0, "Misc", date(2026, 10, 1), "Zero A"),
        Expense(11, 0.0, "Misc", date(2026, 10, 2), "Zero B"),
    ]
    assert find_max(zeros) is zeros[0]
    assert find_min(zeros) is zeros[0]


# --- total_amount tests ---

def test_total_amount_empty_and_single():
    assert total_amount([]) == 0
    assert total_amount((x for x in [])) == 0
    assert abs(total_amount([Expense(1, 19.99, "Food", date(2026, 10, 1), "Meal")]) - 19.99) < 0.001


def test_total_amount_multiple_and_float_tolerance():
    expenses = _sample_expenses()
    assert abs(total_amount(expenses) - 276.50) < 0.001
    assert abs(total_amount(_NonIndexableIterable(expenses)) - 276.50) < 0.001

    float_items = [
        Expense(1, 0.1, "Food", date(2026, 10, 1), "Item 1"),
        Expense(2, 0.2, "Food", date(2026, 10, 2), "Item 2"),
        Expense(3, 0.0, "Food", date(2026, 10, 3), "Free"),
    ]
    assert abs(total_amount(float_items) - 0.3) < 0.001


def test_total_amount_negative_and_dynamic_list():
    dl = DynamicList()
    for e in [
        Expense(1, 100.0, "Shopping", date(2026, 10, 1), "Jacket"),
        Expense(2, -25.0, "Shopping", date(2026, 10, 2), "Partial refund"),
        Expense(3, 10.5, "Food", date(2026, 10, 3), "Lunch"),
    ]:
        dl.append(e)
    assert abs(total_amount(dl) - 85.5) < 0.001
    assert find_max(dl).id == 1
    assert find_min(dl).id == 2


# --- category_totals tests ---

def test_category_totals_empty():
    ht = HashTable()
    returned = category_totals([], ht)
    assert returned is ht
    assert len(ht) == 0


def test_category_totals_groups_and_sums():
    ht = HashTable()
    expenses = _sample_expenses()
    category_totals(_NonIndexableIterable(expenses), ht)

    assert len(ht) == 4
    assert abs(ht.get("Food") - 27.75) < 0.001
    assert abs(ht.get("Rent") - 120.00) < 0.001
    assert abs(ht.get("Transport") - 8.75) < 0.001
    assert abs(ht.get("Entertainment") - 120.00) < 0.001
    assert ht.get("Missing") is None


def test_category_totals_zero_float_tolerance_and_existing_table():
    ht = HashTable()
    ht.put("Food", 10.0)
    expenses = [
        Expense(1, 0.1, "Misc", date(2026, 10, 1), "Candy"),
        Expense(2, 0.0, "ZeroCat", date(2026, 10, 2), "Freebie"),
        Expense(3, 0.2, "Misc", date(2026, 10, 3), "Gum"),
        Expense(4, 5.5, "Food", date(2026, 10, 4), "Snack"),
        Expense(5, 2.5, "ZeroCat", date(2026, 10, 5), "Addon"),
    ]
    category_totals(expenses, ht)
    assert abs(ht.get("Food") - 15.5) < 0.001
    assert abs(ht.get("Misc") - 0.3) < 0.001
    assert abs(ht.get("ZeroCat") - 2.5) < 0.001


def test_category_totals_dynamic_list_negative_and_hash_resize():
    ht = HashTable(capacity=4)
    dl = DynamicList()
    for i in range(1, 10):
        dl.append(Expense(i, float(i), f"Cat{i}", date(2026, 10, i), "Item"))
    dl.append(Expense(10, -2.0, "Cat3", date(2026, 10, 10), "Refund"))

    category_totals(dl, ht)
    assert len(ht) == 9
    assert ht.capacity > 4
    assert abs(ht.get("Cat1") - 1.0) < 0.001
    assert abs(ht.get("Cat3") - 1.0) < 0.001
    assert abs(ht.get("Cat9") - 9.0) < 0.001
