"""Pure-Python implementations of classical sorting algorithms.

Each function returns a NEW sorted list and leaves the input unchanged, which
keeps benchmarking fair (every run starts from the same data).
"""
from __future__ import annotations

import heapq
import random
from typing import List


def insertion_sort(data: List[int]) -> List[int]:
    """O(n^2) in general, O(n) when the input is already sorted."""
    a = list(data)
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def selection_sort(data: List[int]) -> List[int]:
    """Always Theta(n^2) comparisons, but at most n - 1 swaps."""
    a = list(data)
    n = len(a)
    for i in range(n - 1):
        m = min(range(i, n), key=a.__getitem__)
        a[i], a[m] = a[m], a[i]
    return a


def merge_sort(data: List[int]) -> List[int]:
    """Theta(n log n), stable. Bottom-up to avoid Python recursion limits."""
    a = list(data)
    n = len(a)
    width = 1
    buf = [0] * n
    while width < n:
        for lo in range(0, n, 2 * width):
            mid = min(lo + width, n)
            hi = min(lo + 2 * width, n)
            i, j, k = lo, mid, lo
            while i < mid and j < hi:
                if a[j] < a[i]:
                    buf[k] = a[j]
                    j += 1
                else:
                    buf[k] = a[i]
                    i += 1
                k += 1
            buf[k:hi] = a[i:mid] if i < mid else a[j:hi]
        a, buf = buf, a
        width *= 2
    return a


_pivot_rng = random.Random(2024)  # fixed seed -> reproducible benchmarks


def quick_sort(data: List[int]) -> List[int]:
    """Expected O(n log n) on EVERY input. Three-way partition handles many
    duplicates well.

    Note: an earlier version used a median-of-three pivot. The benchmark showed
    it degrading to roughly n^1.6 on already-sorted input, because the 3-way
    partition rearranges the right part into a pattern that defeats
    median-of-three. A uniformly random pivot fixes this (see README).
    """
    a = list(data)
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot = a[_pivot_rng.randint(lo, hi)]  # random pivot
        # Dijkstra's 3-way partition: < pivot | == pivot | > pivot
        lt, i, gt = lo, lo, hi
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        stack.append((lo, lt - 1))
        stack.append((gt + 1, hi))
    return a


def heap_sort(data: List[int]) -> List[int]:
    """Theta(n log n) using the standard library binary heap."""
    h = list(data)
    heapq.heapify(h)  # O(n)
    return [heapq.heappop(h) for _ in range(len(h))]


def counting_sort(data: List[int]) -> List[int]:
    """O(n + k) where k = max - min + 1. Only practical for small ranges."""
    if not data:
        return []
    lo, hi = min(data), max(data)
    counts = [0] * (hi - lo + 1)
    for x in data:
        counts[x - lo] += 1
    out: List[int] = []
    for offset, c in enumerate(counts):
        out.extend([offset + lo] * c)
    return out


ALL_SORTS = {
    "insertion_sort": insertion_sort,
    "selection_sort": selection_sort,
    "merge_sort": merge_sort,
    "quick_sort": quick_sort,
    "heap_sort": heap_sort,
    "counting_sort": counting_sort,
    "builtin_sorted": sorted,  # Timsort, for reference
}
