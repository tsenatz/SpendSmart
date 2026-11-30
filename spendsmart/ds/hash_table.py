class HashTable:
    """Custom hash table with separate chaining. Key = category name (str).

    Do NOT use dict. Build your own hash function and buckets.
    """

    def __init__(self, capacity=8):
        # TODO: buckets, size counter
        raise NotImplementedError

    def _hash(self, key):
        """Turn a string key into a bucket index."""
        raise NotImplementedError

    def put(self, key, value):
        """Insert, or update if key already exists. Resize when load factor > 0.75."""
        raise NotImplementedError

    def get(self, key):
        """Return value for key, or None if missing."""
        raise NotImplementedError

    def delete(self, key):
        """Remove key. Return True if removed, False if not found."""
        raise NotImplementedError

    def contains(self, key):
        raise NotImplementedError

    def keys(self):
        """Return all keys."""
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError
