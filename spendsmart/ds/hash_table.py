class HashTable:
    """Custom hash table with separate chaining. Key = category name (str).

    Do NOT use dict. Build your own hash function and buckets.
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

    def put(self, key, value):
        """Insert, or update if key already exists. Resize when load factor > 0.75."""
        index = self._hash(key)
        bucket = self.buckets[index]
        for entry in bucket:
            if entry[0] == key:
                entry[1] = value
                return
        bucket.append([key, value])
        self.size += 1
        if self.size / self.capacity > 0.75:
            self._resize()

    def get(self, key):
        """Return value for key, or None if missing."""
        index = self._hash(key)
        for entry in self.buckets[index]:
            if entry[0] == key:
                return entry[1]
        return None

    def delete(self, key):
        """Remove key. Return True if removed, False if not found."""
        index = self._hash(key)
        bucket = self.buckets[index]
        for i, entry in enumerate(bucket):
            if entry[0] == key:
                bucket.pop(i)
                self.size -= 1
                return True
        return False

    def contains(self, key):
        """Return True if key exists in the table, False otherwise."""
        index = self._hash(key)
        for entry in self.buckets[index]:
            if entry[0] == key:
                return True
        return False

    def keys(self):
        """Return all keys."""
        result = []
        for bucket in self.buckets:
            for entry in bucket:
                result.append(entry[0])
        return result

    def __len__(self):
        return self.size
