from datetime import date

import pytest

from spendsmart.algorithms.sorting import merge_sort, quick_sort
from spendsmart.ds.dynamic_list import DynamicList
from spendsmart.models.expense import Expense


@pytest.mark.parametrize("sort_fn", [merge_sort, quick_sort])
def test_sort_empty_inputs(sort_fn):
    assert sort_fn([]) == []
    assert sort_fn(DynamicList()) == []
    assert sort_fn(x for x in []) == []


@pytest.mark.parametrize("sort_fn", [merge_sort, quick_sort])
def test_sort_single_element_returns_new_list(sort_fn):
    items = [42]
    result = sort_fn(items)
    assert result == [42]
    assert result is not items


@pytest.mark.parametrize("sort_fn", [merge_sort, quick_sort])
def test_sort_already_sorted_and_reverse_sorted(sort_fn):
    assert sort_fn([1, 2, 3, 4, 5]) == [1, 2, 3, 4, 5]
    assert sort_fn([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("sort_fn", [merge_sort, quick_sort])
def test_sort_duplicates_and_all_equal(sort_fn):
    assert sort_fn([4, 2, 4, 1, 2, 3, 1]) == [1, 1, 2, 2, 3, 4, 4]
    assert sort_fn([7, 7, 7, 7]) == [7, 7, 7, 7]


@pytest.mark.parametrize("sort_fn", [merge_sort, quick_sort])
def test_sort_negative_zero_and_floats(sort_fn):
    assert sort_fn([3.5, -10.0, 0.0, -2.25, 3.5]) == [-10.0, -2.25, 0.0, 3.5, 3.5]


@pytest.mark.parametrize("sort_fn", [merge_sort, quick_sort])
def test_sort_does_not_mutate_original_list(sort_fn):
    items = [5, 2, 4, 1, 3]
    result = sort_fn(items)
    assert items == [5, 2, 4, 1, 3]
    assert result == [1, 2, 3, 4, 5]
    assert result is not items


@pytest.mark.parametrize("sort_fn", [merge_sort, quick_sort])
def test_sort_dynamic_list_and_generator(sort_fn):
    dl = DynamicList()
    for n in [5, 2, 4, 1, 2]:
        dl.append(n)

    result = sort_fn(dl)
    assert type(result) is list
    assert result == [1, 2, 2, 4, 5]
    assert list(dl) == [5, 2, 4, 1, 2]

    assert sort_fn(n for n in [9, 3, 6]) == [3, 6, 9]


@pytest.mark.parametrize("sort_fn", [merge_sort, quick_sort])
def test_sort_expenses_by_amount_date_and_category(sort_fn):
    expenses = DynamicList()
    expenses.append(Expense(1, 50.0, "Transport", date(2026, 2, 1), "Taxi"))
    expenses.append(Expense(2, 12.5, "Food", date(2026, 1, 31), "Lunch"))
    expenses.append(Expense(3, 30.0, "Shopping", date(2026, 1, 15), "Book"))

    by_amount = sort_fn(expenses, key=lambda e: e.amount)
    assert [e.id for e in by_amount] == [2, 3, 1]

    by_date = sort_fn(expenses, key=lambda e: e.date)
    assert [e.id for e in by_date] == [3, 2, 1]

    by_category = sort_fn(expenses, key=lambda e: e.category)
    assert [e.id for e in by_category] == [2, 3, 1]


def test_merge_sort_stability_all_equal_keys():
    expenses = [
        Expense(1, 100.0, "Food", date(2026, 1, 1), "First"),
        Expense(2, 100.0, "Transport", date(2026, 1, 2), "Second"),
        Expense(3, 100.0, "Shopping", date(2026, 1, 3), "Third"),
        Expense(4, 100.0, "Utilities", date(2026, 1, 4), "Fourth"),
    ]
    result = merge_sort(expenses, key=lambda e: e.amount)
    assert [e.id for e in result] == [1, 2, 3, 4]


def test_merge_sort_stability_mixed_equal_and_distinct_keys():
    expenses = [
        Expense(1, 20.0, "Food", date(2026, 3, 1), "A"),
        Expense(2, 10.0, "Transport", date(2026, 3, 1), "B"),
        Expense(3, 20.0, "Food", date(2026, 3, 2), "C"),
        Expense(4, 10.0, "Rent", date(2026, 3, 1), "D"),
        Expense(5, 30.0, "Misc", date(2026, 3, 3), "E"),
        Expense(6, 20.0, "Utilities", date(2026, 3, 1), "F"),
    ]
    by_amount = merge_sort(expenses, key=lambda e: e.amount)
    assert [e.id for e in by_amount] == [2, 4, 1, 3, 6, 5]

    by_date = merge_sort(expenses, key=lambda e: e.date)
    assert [e.id for e in by_date] == [1, 2, 4, 6, 3, 5]
