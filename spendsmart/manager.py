import calendar
from dataclasses import replace
from datetime import date as date_type, datetime as datetime_type
import math

from spendsmart.algorithms.aggregation import find_max, find_min, total_amount
from spendsmart.algorithms.searching import search_by_keyword
from spendsmart.ds.bst import BST
from spendsmart.ds.dynamic_list import DynamicList
from spendsmart.ds.hash_table import HashTable
from spendsmart.models.expense import Expense


class ExpenseManager:
    """Ties the structures together and keeps them IN SYNC:
        DynamicList  - all expenses in entry order
        HashTable    - category -> DynamicList of expenses
        BST          - date -> expenses
    All three hold the SAME Expense objects. Every add/edit/delete updates all three.

    If a Storage is given, saved expenses are loaded at startup and every
    add/edit/delete is written to it BEFORE memory changes, so a failed write
    leaves both unchanged.
    """

    def __init__(self, storage=None):
        self.expenses = DynamicList()
        self.by_category = HashTable()
        self.by_date = BST()
        self._by_id = HashTable()
        self._next_id = 1
        self._storage = storage
        if storage is not None:
            self._load()

    def _load(self):
        """Rebuild all structures from storage.

        add_expense is not reused here: inserting dates in order (or in entry
        order, which is nearly the same) turns the BST into a chain, O(n^2).
        """
        for expense in self._storage.load_all():
            self.expenses.append(expense)
            self._by_id.put(str(expense.id), expense)
            self._add_to_category(expense)

        ordered = (self._by_id.get(str(i)) for i in self._storage.ids_by_date())
        self.by_date.build_from_sorted((e.date, e) for e in ordered)
        self._next_id = self._storage.next_id()

    # ---------- validation and helpers ----------

    @staticmethod
    def _validate_amount(amount):
        if (
            isinstance(amount, bool)
            or not isinstance(amount, (int, float))
            or not math.isfinite(amount)
            or amount < 0
        ):
            raise ValueError("amount must be a finite, non-negative number")

    @staticmethod
    def _validate_category(category):
        if not isinstance(category, str) or not category.strip():
            raise ValueError("category must be a non-empty string")

    @staticmethod
    def _validate_date(expense_date):
        if isinstance(expense_date, datetime_type) or not isinstance(expense_date, date_type):
            raise TypeError("date must be a datetime.date")

    @staticmethod
    def _validate_description(description):
        if not isinstance(description, str):
            raise TypeError("description must be a string")

    @staticmethod
    def _normalize_category(category):
        """' food ' and 'FOOD' both become 'Food', so they share one category."""
        return category.strip().title()

    @staticmethod
    def _is_valid_id(expense_id):
        return not isinstance(expense_id, bool) and isinstance(expense_id, int) and expense_id >= 1

    def _add_to_category(self, expense):
        bucket = self.by_category.get(expense.category)
        if bucket is None:
            bucket = DynamicList()
            self.by_category.put(expense.category, bucket)
        bucket.append(expense)

    def _remove_from_category(self, category, expense_id):
        bucket = self.by_category.get(category)
        if bucket is None:
            return
        for i in range(len(bucket)):
            if bucket.get(i).id == expense_id:
                bucket.remove_at(i)
                break
        if len(bucket) == 0:
            self.by_category.delete(category)

    def _find_expense_index(self, expense_id):
        """Linear search by id in the master list. Returns -1 if not found."""
        for i in range(len(self.expenses)):
            if self.expenses.get(i).id == expense_id:
                return i
        return -1

    # ---------- add / delete / edit ----------

    def add_expense(self, amount, category, date, description=""):
        """Create a new Expense and insert it into the list, hash table and BST."""
        self._validate_amount(amount)
        self._validate_category(category)
        self._validate_date(date)
        self._validate_description(description)
        category = self._normalize_category(category)

        expense = Expense(
            id=self._next_id,
            amount=float(amount),
            category=category,
            date=date,
            description=description,
        )
        if self._storage is not None:
            self._storage.save(expense)
        self._next_id += 1

        self.expenses.append(expense)
        self._by_id.put(str(expense.id), expense)
        self._add_to_category(expense)
        self.by_date.insert(expense.date, expense)
        return expense

    def get_expense(self, expense_id):
        """Return the Expense for expense_id in O(1), or None if not found."""
        if not self._is_valid_id(expense_id):
            return None
        return self._by_id.get(str(expense_id))

    def all_expenses(self):
        """Return all expenses in insertion order as a list."""
        return [expense for expense in self.expenses]

    def __len__(self):
        return len(self.expenses)

    def delete_expense(self, expense_id):
        """Remove an expense by id from all structures. Returns True if found."""
        if self.get_expense(expense_id) is None:
            return False

        if self._storage is not None:
            self._storage.delete(expense_id)

        index = self._find_expense_index(expense_id)
        expense = self.expenses.remove_at(index)
        self._by_id.delete(str(expense.id))
        self._remove_from_category(expense.category, expense.id)
        self.by_date.delete(expense.date, expense)
        return True

    def edit_expense(self, expense_id, **changes):
        """Update amount, category, date and/or description, keeping all
        structures in sync. Returns the updated Expense, or None if the id is
        not found. Raises ValueError/TypeError for invalid fields or values."""
        expense = self.get_expense(expense_id)
        if expense is None:
            return None

        allowed = ("amount", "category", "date", "description")
        for key in changes:
            if key not in allowed:
                raise ValueError(f"Cannot edit field: {key}")

        # Validate everything first, so a bad edit changes nothing.
        if "amount" in changes:
            self._validate_amount(changes["amount"])
        new_category = None
        if "category" in changes:
            self._validate_category(changes["category"])
            new_category = self._normalize_category(changes["category"])
        if "date" in changes:
            self._validate_date(changes["date"])
        if "description" in changes:
            self._validate_description(changes["description"])

        if self._storage is not None:
            values = dict(changes)
            if new_category is not None:
                values["category"] = new_category
            if "amount" in values:
                values["amount"] = float(values["amount"])
            self._storage.update(replace(expense, **values))

        # Category and date decide WHERE the expense is stored, so it must be
        # removed from the old place before the field changes, then re-inserted.
        if new_category is not None and new_category != expense.category:
            self._remove_from_category(expense.category, expense.id)
            expense.category = new_category
            self._add_to_category(expense)

        if "date" in changes and changes["date"] != expense.date:
            self.by_date.delete(expense.date, expense)
            expense.date = changes["date"]
            self.by_date.insert(expense.date, expense)

        # Amount and description are not used for placement: just update them.
        if "amount" in changes:
            expense.amount = float(changes["amount"])
        if "description" in changes:
            expense.description = changes["description"]

        return expense

    # ---------- queries ----------

    def category_total(self, category):
        """Total amount spent in the given category (0.0 if none)."""
        self._validate_category(category)
        category = self._normalize_category(category)
        bucket = self.by_category.get(category)
        if bucket is None:
            return 0.0
        return total_amount(bucket)

    def monthly_total(self, year, month):
        """Total amount spent in the given month, using the BST range query."""
        if isinstance(year, bool) or not isinstance(year, int) or not (1 <= year <= date_type.max.year):
            raise ValueError(f"year must be an integer between 1 and {date_type.max.year}")
        if isinstance(month, bool) or not isinstance(month, int) or not (1 <= month <= 12):
            raise ValueError("month must be an integer between 1 and 12")

        last_day = calendar.monthrange(year, month)[1]
        start = date_type(year, month, 1)
        end = date_type(year, month, last_day)
        return total_amount(self.by_date.range_query(start, end))

    def highest_expense(self):
        """The Expense with the largest amount, or None if empty."""
        return find_max(self.expenses)

    def lowest_expense(self):
        """The Expense with the smallest amount, or None if empty."""
        return find_min(self.expenses)

    def sorted_by(self, field):
        """Return a new sorted list. field: 'amount' | 'date' | 'category'."""
        if field not in ("amount", "date", "category"):
            raise ValueError("field must be 'amount', 'date', or 'category'")
        # Deferred import so the rest of ExpenseManager works while sorting.py is being finished.
        from spendsmart.algorithms.sorting import merge_sort
        return merge_sort(self.expenses, key=lambda e: getattr(e, field))

    def search(self, keyword):
        """Expenses whose description contains keyword (case-insensitive)."""
        return search_by_keyword(self.expenses, keyword)
