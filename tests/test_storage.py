import sqlite3
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

from spendsmart.manager import ExpenseManager
from spendsmart.models.expense import Expense
from spendsmart.storage import Storage


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "test.db")


def open_manager(path):
    return ExpenseManager(Storage(path))


def restart(manager, path):
    manager._storage.close()
    return open_manager(path)


def height(tree):
    deepest, stack = 0, [(tree.root, 1)]
    while stack:
        node, depth = stack.pop()
        if node is not None:
            deepest = max(deepest, depth)
            stack.append((node.left, depth + 1))
            stack.append((node.right, depth + 1))
    return deepest


def test_empty_database(db):
    m = restart(open_manager(db), db)
    assert len(m) == 0
    assert m.by_date.root is None
    assert m.add_expense(1, "Food", date(2026, 1, 1)).id == 1


def test_adds_survive_restart_in_all_structures(db):
    m = open_manager(db)
    m.add_expense(0.1, " food ", date(2026, 11, 3), "café 'quoted'")
    m.add_expense(800, "Transport", date(2026, 11, 1), "taxi")
    m.add_expense(200, "FOOD", date(2026, 11, 3), "")
    before = m.all_expenses()

    m = restart(m, db)

    assert m.all_expenses() == before
    assert m.get_expense(2) == before[1]
    assert m.category_total("food") == pytest.approx(200.1)
    assert [e.id for e in m.by_date.in_order()] == [2, 1, 3]
    # every structure shares the same objects
    for e in m.expenses:
        assert m.get_expense(e.id) is e
        assert any(x is e for x in m.by_date.in_order())
        assert any(x is e for x in m.by_category.get(e.category))


def test_edit_survives_restart(db):
    m = open_manager(db)
    m.add_expense(50, "Food", date(2026, 1, 1), "old")
    m.edit_expense(1, amount=75, category=" rent ", date=date(2026, 2, 2), description="new")

    m = restart(m, db)

    assert m.get_expense(1) == Expense(1, 75.0, "Rent", date(2026, 2, 2), "new")
    assert m.category_total("Food") == 0.0
    assert m.monthly_total(2026, 2) == 75.0


def test_delete_survives_restart_and_id_is_not_reused(db):
    m = open_manager(db)
    m.add_expense(1, "Food", date(2026, 1, 1))
    m.add_expense(2, "Food", date(2026, 1, 2))
    assert m.delete_expense(2)

    m = restart(m, db)

    assert [e.id for e in m.expenses] == [1]
    assert m.add_expense(3, "Food", date(2026, 1, 3)).id == 3


def test_saved_without_closing(db):
    open_manager(db).add_expense(5, "Food", date(2026, 1, 1))
    assert len(open_manager(db)) == 1


def test_data_survives_a_new_process(db):
    code = (
        "import sys; from datetime import date\n"
        "from spendsmart.manager import ExpenseManager\n"
        "from spendsmart.storage import Storage\n"
        "ExpenseManager(Storage(sys.argv[1])).add_expense(9, 'Food', date(2026, 3, 4))\n"
    )
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, "-c", code, db], cwd=root, check=True)
    assert open_manager(db).monthly_total(2026, 3) == 9.0


def test_failed_write_changes_nothing(db):
    m = open_manager(db)
    m.add_expense(5, "Food", date(2026, 1, 1), "keep")
    m._storage.close()  # every write now fails

    with pytest.raises(sqlite3.Error):
        m.add_expense(6, "Food", date(2026, 1, 2))
    with pytest.raises(sqlite3.Error):
        m.edit_expense(1, amount=100, category="Rent")
    with pytest.raises(sqlite3.Error):
        m.delete_expense(1)

    assert m.all_expenses() == [Expense(1, 5.0, "Food", date(2026, 1, 1), "keep")]
    assert len(m.by_date) == 1
    assert m.category_total("Food") == 5.0


def test_load_of_sorted_dates_is_balanced(db):
    storage = Storage(db)
    start = date(2000, 1, 1)
    for i in range(1023):
        storage.save(Expense(i + 1, 1.0, "Food", start + timedelta(days=i)))
    storage.close()

    m = open_manager(db)

    assert len(m.by_date) == 1023
    assert height(m.by_date) == 10  # a chain would be 1023
    assert m.delete_expense(512)  # the root
    assert len(m.by_date.in_order()) == 1022