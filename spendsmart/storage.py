"""SQLite storage for expenses.

The database is only the permanent copy. All queries still run on the custom
structures in memory, which ExpenseManager rebuilds from here at startup.
"""
import sqlite3
from datetime import date

from spendsmart.ds.dynamic_list import DynamicList
from spendsmart.models.expense import Expense

_SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,  -- ids are never reused
    amount      REAL NOT NULL,
    category    TEXT NOT NULL,
    date        TEXT NOT NULL,                      -- YYYY-MM-DD
    description TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses (date, id);
"""


class Storage:
    """Every save/update/delete is committed before the method returns."""

    def __init__(self, path):
        self._conn = sqlite3.connect(path)
        self._conn.executescript(_SCHEMA)

    def save(self, expense):
        """Insert a new expense, keeping the id it already has."""
        with self._conn:
            self._conn.execute(
                "INSERT INTO expenses (id, amount, category, date, description) "
                "VALUES (?, ?, ?, ?, ?)",
                (expense.id, expense.amount, expense.category,
                 expense.date.isoformat(), expense.description),
            )

    def update(self, expense):
        """Overwrite the row with this id. Returns True if it existed."""
        with self._conn:
            cursor = self._conn.execute(
                "UPDATE expenses SET amount = ?, category = ?, date = ?, description = ? "
                "WHERE id = ?",
                (expense.amount, expense.category, expense.date.isoformat(),
                 expense.description, expense.id),
            )
        return cursor.rowcount == 1

    def delete(self, expense_id):
        """Delete the row with this id. Returns True if it existed."""
        with self._conn:
            cursor = self._conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cursor.rowcount == 1

    def load_all(self):
        """All expenses in entry (id) order, as a DynamicList."""
        expenses = DynamicList()
        rows = self._conn.execute(
            "SELECT id, amount, category, date, description FROM expenses ORDER BY id"
        )
        for expense_id, amount, category, day, description in rows:
            expenses.append(Expense(expense_id, amount, category,
                                    date.fromisoformat(day), description))
        return expenses

    def ids_by_date(self):
        """Yield all ids ordered by date, then id (uses the date index)."""
        for row in self._conn.execute("SELECT id FROM expenses ORDER BY date, id"):
            yield row[0]

    def next_id(self):
        """The id for the next new expense (higher than any ever saved)."""
        row = self._conn.execute(
            "SELECT seq FROM sqlite_sequence WHERE name = 'expenses'"
        ).fetchone()
        return 1 if row is None else row[0] + 1

    def close(self):
        self._conn.close()
