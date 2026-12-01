class DynamicList:
    def __init__(self, capacity=4):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._capacity = capacity
        self._data = [None] * capacity
        self._size = 0

    def append(self, item):
        if self._size == self._capacity:
            self._grow()
        self._data[self._size] = item
        self._size += 1

    def _grow(self):
        new_capacity = self._capacity * 2
        new_data = [None] * new_capacity
        for i in range(self._size):
            new_data[i] = self._data[i]
        self._data = new_data
        self._capacity = new_capacity

    def get(self, index):
        self._check_index(index)
        return self._data[index]

    def remove_at(self, index):
        self._check_index(index)
        removed = self._data[index]
        for i in range(index, self._size - 1):
            self._data[i] = self._data[i + 1]
        self._data[self._size - 1] = None
        self._size -= 1
        return removed

    def _check_index(self, index):
        if index < 0 or index >= self._size:
            raise IndexError("index out of range")

    def __len__(self):
        return self._size

    def __iter__(self):
        for i in range(self._size):
            yield self._data[i]
