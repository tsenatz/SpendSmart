class _DynamicArray:
    """Custom dynamic array built from scratch to collect matches without list.append()."""

    def __init__(self, capacity=4):
        self._capacity = capacity
        self._size = 0
        self._data = [None] * self._capacity

    def append(self, item):
        """Append item at the end, doubling the backing array when full. O(1) amortized."""
        if self._size == self._capacity:
            new_capacity = self._capacity * 2
            new_data = [None] * new_capacity
            for i in range(self._size):
                new_data[i] = self._data[i]
            self._data = new_data
            self._capacity = new_capacity

        self._data[self._size] = item
        self._size += 1

    def to_list(self):
        """Return a plain Python list trimmed to the exact number of stored items."""
        result = [None] * self._size
        for i in range(self._size):
            result[i] = self._data[i]
        return result


def _is_blank(text):
    """Return True if text is None, empty, or consists solely of whitespace."""
    if not text:
        return True
    for ch in text:
        if ch not in (" ", "\t", "\n", "\r", "\v", "\f"):
            return False
    return True


def _to_lower_char(ch):
    """Convert an uppercase ASCII letter to lowercase without str.lower()."""
    if "A" <= ch <= "Z":
        return chr(ord(ch) + 32)
    return ch


def _to_lower_chars(text):
    """Build a fixed-size character array with ASCII letters lowercased."""
    length = len(text)
    chars = [None] * length
    for i in range(length):
        chars[i] = _to_lower_char(text[i])
    return chars


def _contains_substring(text, pattern_chars):
    """Case-insensitive linear substring scan over text using a sliding window."""
    text_len = len(text)
    pattern_len = len(pattern_chars)
    if pattern_len == 0:
        return True
    if pattern_len > text_len:
        return False

    for start in range(text_len - pattern_len + 1):
        offset = 0
        while offset < pattern_len and _to_lower_char(text[start + offset]) == pattern_chars[offset]:
            offset += 1
        if offset == pattern_len:
            return True
    return False


def search_by_keyword(expenses, keyword):
    """Linear search: return list of expenses whose description contains keyword
    (case-insensitive). An empty or blank keyword returns []. O(n)."""
    if _is_blank(keyword):
        return []

    target_chars = _to_lower_chars(keyword)
    matches = _DynamicArray()
    for expense in expenses:
        description = expense.description or ""
        if _contains_substring(description, target_chars):
            matches.append(expense)
    return matches.to_list()
