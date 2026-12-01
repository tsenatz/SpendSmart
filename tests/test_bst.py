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
