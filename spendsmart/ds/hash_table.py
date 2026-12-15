class HashTable:
    """Custom hash table with separate chaining. Key = category name (str).
    """

    def __init__(self, capacity=8):
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self.size = 0
        self.buckets = [[] for _ in range(self.capacity)]

    def _hash(self, key):
        """Turn a string key into a bucket index."""
        if not isinstance(key, str):
            raise TypeError("Key must be a string")
        hash_value = 0
        for char in key:
            hash_value = (hash_value * 31 + ord(char)) % self.capacity
        return hash_value

    def _resize(self):
        """Double the number of buckets and rehash all existing entries."""
        old_buckets = self.buckets
        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]
        for bucket in old_buckets:
            for key, value in bucket:
                index = self._hash(key)
                self.buckets[index].append([key, value])

    def _find_entry(self, key):
        """Locate key in its bucket, returning (bucket, index, entry_or_None)."""
        index = self._hash(key)
        bucket = self.buckets[index]
        for i, entry in enumerate(bucket):
            if entry[0] == key:
                return bucket, i, entry
        return bucket, -1, None

    def _entries(self):
        """Yield each [key, value] entry across all buckets."""
        for bucket in self.buckets:
            for entry in bucket:
                yield entry

    def put(self, key, value):
        """Insert, or update if key already exists. Resize when load factor > 0.75."""
        bucket, _, entry = self._find_entry(key)
        if entry is not None:
            entry[1] = value
            return
        bucket.append([key, value])
        self.size += 1
        if self.size / self.capacity > 0.75:
            self._resize()

    def get(self, key, default=None):
        """Return value for key, or default (None) if missing."""
        _, _, entry = self._find_entry(key)
        return entry[1] if entry is not None else default

    def delete(self, key):
        """Remove key. Return True if removed, False if not found."""
        bucket, index, _ = self._find_entry(key)
        if index == -1:
            return False
        bucket.pop(index)
        self.size -= 1
        return True

    def contains(self, key):
        """Return True if key exists in the table, False otherwise."""
        _, _, entry = self._find_entry(key)
        return entry is not None

    def keys(self):
        """Return all keys."""
        return [entry[0] for entry in self._entries()]

    def values(self):
        """Return all values."""
        return [entry[1] for entry in self._entries()]

    def items(self):
        """Return all (key, value) pairs."""
        return [(entry[0], entry[1]) for entry in self._entries()]

    def __contains__(self, key):
        return self.contains(key)

    def __iter__(self):
        for entry in self._entries():
            yield entry[0]

    def __len__(self):
        return self.size
