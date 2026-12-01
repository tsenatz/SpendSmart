from datetime import date
from spendsmart.algorithms.sorting import merge_sort
from spendsmart.models.expense import Expense
from spendsmart.ds.dynamic_list import DynamicList
1. Test empty input
def test_empty_input():
assert merge_sort([]) == []
2. Test one item
def test_one_item():
assert merge_sort([5]) == [5]
3. Test already sorted input
def test_already_sorted():
assert merge_sort([1, 2, 3, 4]) == [1, 2, 3, 4]
4. Test reverse sorted input
def test_reverse_sorted():
assert merge_sort([4, 3, 2, 1]) == [1, 2, 3, 4]
5. Test duplicate values
def test_duplicate_values():
assert merge_sort([4, 2, 4, 1, 2]) == [1, 2, 2, 4, 4]
6. Test all equal values
def test_all_equal_values():
assert merge_sort([3, 3, 3, 3]) == [3, 3, 3, 3]
7. Test original input is unchanged
def test_original_input_unchanged():
items = [5, 2, 4, 1]
result = merge_sort(items)
assert items == [5, 2, 4, 1]
assert result == [1, 2, 4, 5]
assert result is not items
8. Test sorting DynamicList
def test_sort_dynamic_list():
items = DynamicList()
items.append(5)
items.append(2)
items.append(4)
items.append(1)
assert merge_sort(items) == [1, 2, 4, 5]
9. Test sorting expenses by amount
def test_sort_by_amount():
expenses = [
Expense(1, 500, "Food", date(2026, 1, 1)),
Expense(2, 100, "Transport", date(2026, 1, 2)),
Expense(3, 300, "Shopping", date(2026, 1, 3))
]
result = merge_sort(expenses, key=lambda e: e.amount)

assert [e.id for e in result] == [2, 3, 1]
10. Test sorting expenses by date
def test_sort_by_date():
expenses = [
Expense(1, 100, "Food", date(2026, 3, 1)),
Expense(2, 200, "Food", date(2026, 1, 1)),
Expense(3, 300, "Food", date(2026, 2, 1))
]
result = merge_sort(expenses, key=lambda e: e.date)

assert [e.id for e in result] == [2, 3, 1]
11. Test sorting expenses by category
def test_sort_by_category():
expenses = [
Expense(1, 100, "Transport", date(2026, 1, 1)),
Expense(2, 200, "Food", date(2026, 1, 2)),
Expense(3, 300, "Shopping", date(2026, 1, 3))
]
result = merge_sort(expenses, key=lambda e: e.category)

assert [e.id for e in result] == [2, 1, 3]
12. Test stability
def test_stability():
expenses = [
Expense(1, 100, "Food", date(2026, 1, 1)),
Expense(2, 100, "Transport", date(2026, 1, 2)),
Expense(3, 100, "Shopping", date(2026, 1, 3))
]
result = merge_sort(expenses, key=lambda e: e.amount)

assert [e.id for e in result] == [1, 2, 3]
