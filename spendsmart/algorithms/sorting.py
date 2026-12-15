from spendsmart.ds.dynamic_list import DynamicList


def _to_dynamic_list(items):
    """Copy any iterable into a new DynamicList."""
    arr = DynamicList()
    for item in items:
        arr.append(item)
    return arr


def _slice(arr, start, end):
    """Return a new DynamicList containing items in [start, end)."""
    out = DynamicList()
    for i in range(start, end):
        out.append(arr.get(i))
    return out


def _concat(*lists):
    """Combine multiple DynamicList instances into one DynamicList."""
    result = DynamicList()
    for dl in lists:
        for item in dl:
            result.append(item)
    return result

from spendsmart.ds.dynamic_list import DynamicList as _DynamicArray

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
def _merge(left, right, key):
    """Merge two sorted DynamicLists stably, taking from left when keys are equal."""
    result = DynamicList()
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if key(left.get(i)) <= key(right.get(j)):
            result.append(left.get(i))
            i += 1
        else:
            result.append(right.get(j))
            j += 1

    while i < len(left):
        result.append(left.get(i))
        i += 1

    while j < len(right):
        result.append(right.get(j))
        j += 1

    return result


def merge_sort(items, key=lambda x: x):
    """Return a new Python list sorted ascending by key(item). Stable, O(n log n)."""
    arr = _to_dynamic_list(items)

    def _sort(sub):
        if len(sub) <= 1:
            return sub
        mid = len(sub) // 2
        left = _sort(_slice(sub, 0, mid))
        right = _sort(_slice(sub, mid, len(sub)))
        return _merge(left, right, key)

    return _sort(arr).to_list()


def quick_sort(items, key=lambda x: x):
    """Return a new Python list sorted ascending by key(item). O(n log n) average."""
    arr = _to_dynamic_list(items)

    def _sort(sub):
        if len(sub) <= 1:
            return sub

        pivot_key = key(sub.get(len(sub) // 2))
        less = DynamicList()
        equal = DynamicList()
        greater = DynamicList()

        for item in sub:
            item_key = key(item)
            if item_key < pivot_key:
                less.append(item)
            elif item_key > pivot_key:
                greater.append(item)
            else:
                equal.append(item)

        return _concat(_sort(less), equal, _sort(greater))

    return _sort(arr).to_list()