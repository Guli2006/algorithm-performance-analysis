"""Search algorithms. Each returns the index of ``target`` or -1."""
from __future__ import annotations

from typing import Sequence


def linear_search(a: Sequence[int], target: int) -> int:
    for i, x in enumerate(a):
        if x == target:
            return i
    return -1


def binary_search(a: Sequence[int], target: int) -> int:
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def interpolation_search(a: Sequence[int], target: int) -> int:
    lo, hi = 0, len(a) - 1
    while lo <= hi and a[lo] <= target <= a[hi]:
        if a[hi] == a[lo]:
            return lo if a[lo] == target else -1
        pos = lo + (target - a[lo]) * (hi - lo) // (a[hi] - a[lo])
        if a[pos] == target:
            return pos
        if a[pos] < target:
            lo = pos + 1
        else:
            hi = pos - 1
    return -1


def exponential_search(a: Sequence[int], target: int) -> int:
    if not a:
        return -1
    if a[0] == target:
        return 0
    bound = 1
    while bound < len(a) and a[bound] < target:
        bound *= 2
    lo, hi = bound // 2, min(bound, len(a) - 1)
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


ALL_SEARCHES = {
    "linear_search": linear_search,
    "binary_search": binary_search,
    "interpolation_search": interpolation_search,
    "exponential_search": exponential_search,
}
