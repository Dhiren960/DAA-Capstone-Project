"""
sorting.py  -  Phase 2 (part 1): Parcel prioritisation

Parcels are ordered by:
    1. earliest delivery deadline first
    2. if deadlines are equal, higher priority first

Merge Sort is the main algorithm (O(n log n) in every case, and stable).
Insertion Sort and Quick Sort are included only so Phase 4 can compare them.
"""
import random


def sort_key(parcel):
    """Smaller key = delivered earlier."""
    return (parcel["deadline"], -parcel["priority"])


def merge_sort(items, key=sort_key):
    """Stable merge sort. Returns a NEW sorted list. Time O(n log n), space O(n)."""
    if len(items) <= 1:
        return items[:]
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # "<=" keeps the sort stable (left element wins on ties)
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def insertion_sort(items, key=sort_key):
    """Simple O(n^2) sort - used only for comparison in Phase 4."""
    arr = items[:]
    for i in range(1, len(arr)):
        current = arr[i]
        j = i - 1
        while j >= 0 and key(arr[j]) > key(current):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = current
    return arr


def quick_sort(items, key=sort_key):
    """Randomised quick sort - O(n log n) average, O(n^2) worst case."""
    if len(items) <= 1:
        return items[:]
    pivot = items[random.randrange(len(items))]
    pk = key(pivot)
    less = [x for x in items if key(x) < pk]
    equal = [x for x in items if key(x) == pk]
    greater = [x for x in items if key(x) > pk]
    return quick_sort(less, key) + equal + quick_sort(greater, key)
