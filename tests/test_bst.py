import pytest
import unittest
from datetime import date

from spendsmart.ds.bst import BST


class Expense:
    """A tiny expense. Your delete() compares expenses by .id."""

    def __init__(self, id, amount=0):
        self.id = id
        self.amount = amount


def day(n):
    """Shortcut: day(5) -> January 5, 2024."""
    return date(2024, 1, n)


def ids(expenses):
    """Turn a list of expenses into a list of ids, easier to compare."""
    return [e.id for e in expenses]


def make_tree():
    """Build this tree (each node holds one expense whose id = the day):

            10
           /  \\
          5    15
         / \\
        3   7
    """
    tree = BST()
    for n in [10, 5, 15, 3, 7]:
        tree.insert(day(n), Expense(n))
    return tree

# test insertion
class TestInsert(unittest.TestCase):
    def test_empty_tree(self):
        tree = BST()
        self.assertIsNone(tree.root)
        self.assertEqual(len(tree), 0)

    def test_first_insert_becomes_root(self):
        tree = BST()
        tree.insert(day(10), Expense(1))
        self.assertEqual(tree.root.key, day(10))
        self.assertEqual(len(tree), 1)

    def test_smaller_goes_left_larger_goes_right(self):
        tree = make_tree()
        self.assertEqual(tree.root.left.key, day(5))
        self.assertEqual(tree.root.right.key, day(15))
        self.assertEqual(tree.root.left.left.key, day(3))
        self.assertEqual(tree.root.left.right.key, day(7))

    def test_same_date_goes_in_same_node(self):
        tree = BST()
        tree.insert(day(10), Expense(1))
        tree.insert(day(10), Expense(2))
        self.assertEqual(ids(tree.root.values), [1, 2])
        self.assertIsNone(tree.root.left)
        self.assertIsNone(tree.root.right)

    def test_size_counts_expenses(self):
        tree = make_tree()
        self.assertEqual(len(tree), 5)
        tree.insert(day(10), Expense(99))
        self.assertEqual(len(tree), 6)

# test in order method
class TestInOrder(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(BST().in_order(), [])

    def test_sorted_by_date(self):
        tree = make_tree()
        self.assertEqual(ids(tree.in_order()), [3, 5, 7, 10, 15])

    def test_includes_duplicate_dates(self):
        tree = make_tree()
        tree.insert(day(5), Expense(50))
        self.assertEqual(ids(tree.in_order()), [3, 5, 50, 7, 10, 15])
        
# test deletion
class TestDelete(unittest.TestCase):
    def test_delete_one_of_two_expenses_on_same_date(self):
        tree = make_tree()
        tree.insert(day(5), Expense(50))
        result = tree.delete(day(5), Expense(5))
        self.assertTrue(result)
        self.assertEqual(ids(tree.root.left.values), [50])  # node is kept
        self.assertEqual(len(tree), 5)

    def test_delete_leaf(self):
        tree = make_tree()
        tree.delete(day(3), Expense(3))
        self.assertIsNone(tree.root.left.left)
        self.assertEqual(ids(tree.in_order()), [5, 7, 10, 15])
        self.assertEqual(len(tree), 4)

    def test_delete_node_with_one_child(self):
        tree = make_tree()
        tree.insert(day(20), Expense(20))  # now 15 has one child (20)
        tree.delete(day(15), Expense(15))
        self.assertEqual(tree.root.right.key, day(20))
        self.assertEqual(ids(tree.in_order()), [3, 5, 7, 10, 20])

    def test_delete_node_with_two_children(self):
        tree = make_tree()
        tree.delete(day(5), Expense(5))  # 5 has children 3 and 7
        self.assertEqual(tree.root.left.key, day(7))  # successor takes its place
        self.assertEqual(ids(tree.in_order()), [3, 7, 10, 15])
        self.assertEqual(len(tree), 4)

    def test_delete_root(self):
        tree = make_tree()
        tree.delete(day(10), Expense(10))
        # 15 replaces 10, which leaves the left side too tall, so 5 rotates up
        self.assertEqual(tree.root.key, day(5))
        self.assertEqual(ids(tree.in_order()), [3, 5, 7, 15])

    def test_delete_only_node(self):
        tree = BST()
        tree.insert(day(1), Expense(1))
        tree.delete(day(1), Expense(1))
        self.assertIsNone(tree.root)
        self.assertEqual(len(tree), 0)

    def test_delete_date_not_in_tree(self):
        tree = make_tree()
        self.assertFalse(tree.delete(day(30), Expense(1)))
        self.assertEqual(len(tree), 5)

    def test_delete_wrong_id_on_existing_date(self):
        tree = make_tree()
        self.assertFalse(tree.delete(day(10), Expense(999)))
        self.assertEqual(len(tree), 5)

# test balancing
class TestBalance(unittest.TestCase):
    def check(self, node):
        """Return the real height, checking every node is balanced."""
        if node is None:
            return 0
        left, right = self.check(node.left), self.check(node.right)
        self.assertLessEqual(abs(left - right), 1)
        self.assertEqual(node.height, 1 + max(left, right))
        return node.height

    def test_sorted_inserts_and_deletes_stay_balanced(self):
        tree = BST()
        for n in range(1, 32):
            tree.insert(day(n), Expense(n))
            self.check(tree.root)
        self.assertEqual(tree.root.height, 5)  # 31 nodes, not a chain of 31

        for n in range(1, 21):
            self.assertTrue(tree.delete(day(n), Expense(n)))
            self.check(tree.root)
        self.assertEqual(ids(tree.in_order()), list(range(21, 32)))

# test ranged query
class TestRangeQuery(unittest.TestCase):
    def test_empty_tree(self):
        self.assertEqual(BST().range_query(day(1), day(31)), [])

    def test_month_boundary(self):
        # Feb 1 is inserted first even though its day number (1) is smaller
        # than Jan 31's (31). The tree must compare full dates, not day numbers.
        jan31 = date(2024, 1, 31)
        feb1 = date(2024, 2, 1)
        tree = BST()
        tree.insert(feb1, Expense(1))
        tree.insert(jan31, Expense(31))
        self.assertEqual(ids(tree.in_order()), [31, 1])
        self.assertEqual(ids(tree.range_query(jan31, jan31)), [31])
        self.assertEqual(ids(tree.range_query(feb1, feb1)), [1])
        self.assertEqual(ids(tree.range_query(jan31, feb1)), [31, 1])

    def test_basic_range(self):
        tree = make_tree()
        result = tree.range_query(day(4), day(10))
        self.assertEqual(ids(result), [5, 7, 10])

    def test_range_is_inclusive(self):
        tree = make_tree()
        result = tree.range_query(day(5), day(10))
        self.assertEqual(ids(result), [5, 7, 10])

    def test_single_day(self):
        tree = make_tree()
        self.assertEqual(ids(tree.range_query(day(7), day(7))), [7])

    def test_no_matches(self):
        tree = make_tree()
        self.assertEqual(tree.range_query(day(11), day(14)), [])

    def test_everything(self):
        tree = make_tree()
        result = tree.range_query(day(1), day(31))
        self.assertEqual(ids(result), [3, 5, 7, 10, 15])

    def test_start_after_end(self):
        tree = make_tree()
        self.assertEqual(tree.range_query(day(15), day(5)), [])

    def test_includes_duplicate_dates(self):
        tree = make_tree()
        tree.insert(day(7), Expense(70))
        result = tree.range_query(day(7), day(7))
        self.assertEqual(ids(result), [7, 70])

if __name__ == "__main__":
    unittest.main()


# ---------- build_from_sorted ----------

def _dated(expense_id, d):
    expense = Expense(expense_id)
    expense.date = date(2026, 1, d)
    return expense


def _built(*days):
    """Tree built from one expense per day number (January 2026), ids 1..n."""
    items = [_dated(i + 1, d) for i, d in enumerate(days)]
    tree = BST()
    tree.build_from_sorted((e.date, e) for e in items)
    return tree, items


def test_build_from_sorted_empty():
    tree, _ = _built()
    assert tree.root is None
    assert len(tree) == 0


def test_build_from_sorted_single():
    tree, items = _built(5)
    assert tree.in_order() == items
    assert tree.root.left is None and tree.root.right is None


def test_build_from_sorted_duplicate_dates_share_a_node():
    tree, items = _built(1, 1, 1)
    assert len(tree) == 3
    assert tree.root.values == items
    assert tree.root.left is None and tree.root.right is None


def test_build_from_sorted_range_query_boundaries():
    tree, items = _built(1, 2, 2, 3, 5)
    assert tree.range_query(date(2026, 1, 2), date(2026, 1, 3)) == items[1:4]
    assert tree.range_query(date(2026, 1, 4), date(2026, 1, 4)) == []


def test_build_from_sorted_then_insert_and_delete():
    tree, items = _built(1, 3, 5, 7, 9)
    assert tree.root.height == 3
    extra = _dated(6, 4)
    assert tree.insert(extra.date, extra)
    assert tree.delete(items[2].date, items[2])
    assert tree.in_order() == [items[0], items[1], extra, items[3], items[4]]
    assert len(tree) == 5


def test_build_from_sorted_rejects_unsorted_or_non_empty():
    a = _dated(1, 2)
    b = _dated(2, 1)
    with pytest.raises(ValueError):
        BST().build_from_sorted([(a.date, a), (b.date, b)])
    tree = BST()
    tree.insert(a.date, a)
    with pytest.raises(ValueError):
        tree.build_from_sorted([(b.date, b)])
