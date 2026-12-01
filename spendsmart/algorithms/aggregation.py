_MISSING = object()


def _find_extreme(expenses, key, find_maximum):
    """Single-pass scan returning the item with the largest or smallest key, or None."""
    best = _MISSING
    best_key = _MISSING
    for expense in expenses:
        current_key = key(expense)
        if best is _MISSING:
            best = expense
            best_key = current_key
        elif (current_key > best_key) if find_maximum else (current_key < best_key):
            best = expense
            best_key = current_key
    return None if best is _MISSING else best


def find_max(expenses, key=lambda e: e.amount):
    """Return the expense with the largest key, or None if empty. O(n). No max()."""
    return _find_extreme(expenses, key, find_maximum=True)


def find_min(expenses, key=lambda e: e.amount):
    """Return the expense with the smallest key, or None if empty. O(n). No min()."""
    return _find_extreme(expenses, key, find_maximum=False)


def total_amount(expenses):
    """Sum of amounts. 0 for empty input."""
    total = 0
    for expense in expenses:
        total += expense.amount
    return total


def category_totals(expenses, hash_table):
    """Fill the given HashTable with category -> total amount. O(n)."""
    for expense in expenses:
        existing = hash_table.get(expense.category)
        new_total = expense.amount if existing is None else existing + expense.amount
        hash_table.put(expense.category, new_total)
    return hash_table
