def _to_list(items):
    """Copy any iterable into a new Python list."""
    arr = []
    for item in items:
        arr.append(item)
    return arr


def _merge(left, right, key):
    """Merge two sorted lists stably, taking from left when keys are equal."""
    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    while i < len(left):
        result.append(left[i])
        i += 1

    while j < len(right):
        result.append(right[j])
        j += 1

    return result


def merge_sort(items, key=lambda x: x):
    """Return a new Python list sorted ascending by key(item). Stable, O(n log n)."""
    arr = _to_list(items)

    def _sort(sub):
        if len(sub) <= 1:
            return sub
        mid = len(sub) // 2
        left = _sort(sub[:mid])
        right = _sort(sub[mid:])
        return _merge(left, right, key)

    return _sort(arr)


def quick_sort(items, key=lambda x: x):
    """Return a new Python list sorted ascending by key(item). O(n log n) average."""
    arr = _to_list(items)

    def _sort(sub):
        if len(sub) <= 1:
            return sub

        pivot_key = key(sub[len(sub) // 2])
        less = []
        equal = []
        greater = []

        for item in sub:
            item_key = key(item)
            if item_key < pivot_key:
                less.append(item)
            elif item_key > pivot_key:
                greater.append(item)
            else:
                equal.append(item)

        return _sort(less) + equal + _sort(greater)

    return _sort(arr)
