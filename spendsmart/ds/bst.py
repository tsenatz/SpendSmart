class BSTNode:
    def __init__(self, key, value):
        self.key = key          # a datetime.date
        self.values = [value]   # several expenses can share the same date
        self.left = None
        self.right = None


class BST:
    """Binary Search Tree keyed by date. Handles duplicate dates via node.values."""

    def __init__(self):
        self.root = None
        self.size = 0           # number of stored expenses

    def insert(self, key, value):
        """Insert expense under its date. Duplicate date -> append to node.values."""
        raise NotImplementedError

    def delete(self, key, value):
        """Remove one specific expense under that date.
        If the node becomes empty, remove the node (0, 1 or 2 children cases)."""
        raise NotImplementedError

    def in_order(self):
        """Return all expenses in chronological order (list)."""
        raise NotImplementedError

    def range_query(self, start, end):
        """Return all expenses with start <= date <= end. Skip subtrees that
        cannot contain matches: O(log n + k)."""
        raise NotImplementedError

    def __len__(self):
        return self.size
