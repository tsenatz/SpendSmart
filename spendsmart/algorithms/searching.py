def _contains_substring(text, pattern):
    """Linear pattern-matching scan: return True if pattern occurs in text."""
    text_len = len(text)
    pattern_len = len(pattern)
    if pattern_len == 0:
        return True
    if pattern_len > text_len:
        return False

    for start in range(text_len - pattern_len + 1):
        offset = 0
        while offset < pattern_len and text[start + offset] == pattern[offset]:
            offset += 1
        if offset == pattern_len:
            return True
    return False


def search_by_keyword(expenses, keyword):
    """Linear search: return list of expenses whose description contains keyword
    (case-insensitive). expenses is any iterable. O(n)."""
    if keyword is None:
        return []

    target = keyword.lower()
    matches = []
    for expense in expenses:
        description = (expense.description or "").lower()
        if _contains_substring(description, target):
            matches.append(expense)
    return matches
