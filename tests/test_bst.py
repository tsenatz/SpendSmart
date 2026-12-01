import unittest
from datetime import date

from bst import BST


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
