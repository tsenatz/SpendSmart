class DynamicList:
    """Custom dynamic array. Stores all expenses in insertion order.

    Use a fixed-size backing array (e.g. [None] * capacity) that YOU resize.
    Do not just wrap Python's list.append().
    """

    def __init__(self, capacity=4):
        # TODO: backing array, size counter, capacity
        raise NotImplementedError

    def append(self, item):
        """Add to end. Grow (double capacity) when full. O(1) amortized."""
        raise NotImplementedError

    def get(self, index):
        """Return item at index. Raise IndexError if out of range. O(1)."""
        raise NotImplementedError

    def remove_at(self, index):
        """Remove item at index, shift left, return removed item. O(n)."""
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError
