def find_max(expenses, key=lambda e: e.amount):
    """Return the expense with the largest key, or None if empty. O(n). No max()."""
    raise NotImplementedError


def find_min(expenses, key=lambda e: e.amount):
    """Return the expense with the smallest key, or None if empty. O(n). No min()."""
    raise NotImplementedError


def total_amount(expenses):
    """Sum of amounts. 0 for empty input."""
    raise NotImplementedError


def category_totals(expenses, hash_table):
    """Fill the given HashTable with category -> total amount. O(n)."""
    raise NotImplementedError
