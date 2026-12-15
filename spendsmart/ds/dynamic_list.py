class DynamicList:
    """Custom dynamic array. Stores all expenses in the order they were entered."""

    def __init__(self, capacity=4):
        """Create an empty list. capacity is the starting size of the backing
        array and must be at least 1 (raises ValueError otherwise)."""
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("capacity must be an integer")
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._capacity = capacity  # how many slots the backing array has
        self._data = [None] * capacity  # the backing array
        self._size = 0  # how many slots are actually used

    def append(self, item):
        """Add item at the end. If the array is full, double its capacity first.
        Time: O(1) amortized (an occasional O(n) copy when growing)."""
        if self._size == self._capacity:
            self._grow()
        self._data[self._size] = item
        self._size += 1

    def _grow(self):
        """Double the capacity: make a bigger array and copy every item over."""
        new_capacity = self._capacity * 2
        new_data = [None] * new_capacity
        for i in range(self._size):
            new_data[i] = self._data[i]
        self._data = new_data
        self._capacity = new_capacity

    def get(self, index):
        """Return the item at index. Raises IndexError if index is negative or
        >= len(self). Time: O(1)."""
        self._check_index(index)
        return self._data[index]

    def remove_at(self, index):
        """Remove and return the item at index. Items after it shift one place
        left to close the gap. Raises IndexError if index is invalid.
        Time: O(n)."""
        self._check_index(index)
        removed = self._data[index]
        for i in range(index, self._size - 1):
            self._data[i] = self._data[i + 1]
        self._data[self._size - 1] = None  # clear the now-unused last slot
        self._size -= 1
        return removed

    def _check_index(self, index):
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("index must be an integer")

        if index < 0 or index >= self._size:
            raise IndexError("index out of range")
            
    def to_list(self):
        "returns a list"
            result = []
            for i in range(self._size):
                result.append(self._data[i])
            return result

    def to_list(self):
        "returns a list"
        result = []
        for i in range(self._size):
            result.append(self._data[i])
        return result

    def __len__(self):
        """Number of stored items (not the capacity)."""
        return self._size

    def __iter__(self):
        """Walk the stored items in insertion order (empty slots are skipped)."""
        for i in range(self._size):
            yield self._data[i]
