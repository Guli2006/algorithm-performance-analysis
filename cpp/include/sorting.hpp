// sorting.hpp
// Classical comparison and non-comparison sorting algorithms.
// All functions sort a std::vector<int> in place in non-decreasing order.
//
// Complexity summary (n = number of elements, k = value range):
//   insertion_sort : O(n^2) worst/average, O(n) best (already sorted)
//   selection_sort : O(n^2) always
//   merge_sort     : O(n log n) always, O(n) extra memory
//   quick_sort     : O(n log n) expected (median-of-three pivot), O(n^2) worst
//   heap_sort      : O(n log n) always, O(1) extra memory
//   counting_sort  : O(n + k)
//   radix_sort     : O(d * (n + b)), d = digits, b = base (256 here)
#pragma once

#include <algorithm>
#include <cstdint>
#include <vector>

namespace algo {

inline void insertion_sort(std::vector<int>& a) {
    for (std::size_t i = 1; i < a.size(); ++i) {
        int key = a[i];
        std::size_t j = i;
        // Shift larger elements one position to the right.
        while (j > 0 && a[j - 1] > key) {
            a[j] = a[j - 1];
            --j;
        }
        a[j] = key;
    }
}

inline void selection_sort(std::vector<int>& a) {
    const std::size_t n = a.size();
    for (std::size_t i = 0; i + 1 < n; ++i) {
        std::size_t min_idx = i;
        for (std::size_t j = i + 1; j < n; ++j)
            if (a[j] < a[min_idx]) min_idx = j;
        std::swap(a[i], a[min_idx]);
    }
}

namespace detail {

inline void merge(std::vector<int>& a, std::vector<int>& buf,
                  std::size_t lo, std::size_t mid, std::size_t hi) {
    std::size_t i = lo, j = mid, k = lo;
    while (i < mid && j < hi) buf[k++] = (a[j] < a[i]) ? a[j++] : a[i++];
    while (i < mid) buf[k++] = a[i++];
    while (j < hi) buf[k++] = a[j++];
    std::copy(buf.begin() + lo, buf.begin() + hi, a.begin() + lo);
}

inline void merge_sort_rec(std::vector<int>& a, std::vector<int>& buf,
                           std::size_t lo, std::size_t hi) {
    if (hi - lo < 2) return;
    std::size_t mid = lo + (hi - lo) / 2;
    merge_sort_rec(a, buf, lo, mid);
    merge_sort_rec(a, buf, mid, hi);
    if (a[mid - 1] <= a[mid]) return;  // already ordered: skip merge
    merge(a, buf, lo, mid, hi);
}

// Median-of-three pivot selection reduces the chance of the O(n^2) case
// on sorted / reverse-sorted input.
inline int median_of_three(std::vector<int>& a, int lo, int hi) {
    int mid = lo + (hi - lo) / 2;
    if (a[mid] < a[lo]) std::swap(a[mid], a[lo]);
    if (a[hi] < a[lo]) std::swap(a[hi], a[lo]);
    if (a[hi] < a[mid]) std::swap(a[hi], a[mid]);
    return a[mid];
}

inline void quick_sort_rec(std::vector<int>& a, int lo, int hi) {
    // Loop on the larger side, recurse on the smaller side:
    // keeps recursion depth O(log n).
    while (hi - lo > 16) {
        int pivot = median_of_three(a, lo, hi);
        int i = lo, j = hi;
        while (i <= j) {  // Hoare-style partition
            while (a[i] < pivot) ++i;
            while (a[j] > pivot) --j;
            if (i <= j) std::swap(a[i++], a[j--]);
        }
        if (j - lo < hi - i) {
            quick_sort_rec(a, lo, j);
            lo = i;
        } else {
            quick_sort_rec(a, i, hi);
            hi = j;
        }
    }
    // Small ranges: insertion sort is faster in practice.
    for (int x = lo + 1; x <= hi; ++x) {
        int key = a[x], y = x;
        while (y > lo && a[y - 1] > key) { a[y] = a[y - 1]; --y; }
        a[y] = key;
    }
}

inline void sift_down(std::vector<int>& a, std::size_t root, std::size_t n) {
    while (true) {
        std::size_t largest = root, l = 2 * root + 1, r = l + 1;
        if (l < n && a[l] > a[largest]) largest = l;
        if (r < n && a[r] > a[largest]) largest = r;
        if (largest == root) return;
        std::swap(a[root], a[largest]);
        root = largest;
    }
}

}  // namespace detail

inline void merge_sort(std::vector<int>& a) {
    std::vector<int> buf(a.size());
    detail::merge_sort_rec(a, buf, 0, a.size());
}

inline void quick_sort(std::vector<int>& a) {
    if (a.size() > 1) detail::quick_sort_rec(a, 0, static_cast<int>(a.size()) - 1);
}

inline void heap_sort(std::vector<int>& a) {
    const std::size_t n = a.size();
    // Build max-heap bottom-up in O(n).
    for (std::size_t i = n / 2; i-- > 0;) detail::sift_down(a, i, n);
    for (std::size_t end = n; end-- > 1;) {
        std::swap(a[0], a[end]);
        detail::sift_down(a, 0, end);
    }
}

// Counting sort for arbitrary int range [min, max].
inline void counting_sort(std::vector<int>& a) {
    if (a.empty()) return;
    auto [mn_it, mx_it] = std::minmax_element(a.begin(), a.end());
    const long long mn = *mn_it, mx = *mx_it;
    std::vector<std::size_t> cnt(static_cast<std::size_t>(mx - mn + 1), 0);
    for (int x : a) ++cnt[static_cast<std::size_t>(x - mn)];
    std::size_t k = 0;
    for (std::size_t v = 0; v < cnt.size(); ++v)
        while (cnt[v]--) a[k++] = static_cast<int>(v + mn);
}

// LSD radix sort, base 256, handles negative numbers by flipping the sign bit.
inline void radix_sort(std::vector<int>& a) {
    const std::size_t n = a.size();
    std::vector<std::uint32_t> keys(n), tmp(n);
    for (std::size_t i = 0; i < n; ++i)
        keys[i] = static_cast<std::uint32_t>(a[i]) ^ 0x80000000u;
    for (int shift = 0; shift < 32; shift += 8) {
        std::size_t count[257] = {0};
        for (auto k : keys) ++count[((k >> shift) & 0xFF) + 1];
        for (int b = 0; b < 256; ++b) count[b + 1] += count[b];
        for (auto k : keys) tmp[count[(k >> shift) & 0xFF]++] = k;
        keys.swap(tmp);
    }
    for (std::size_t i = 0; i < n; ++i)
        a[i] = static_cast<int>(keys[i] ^ 0x80000000u);
}

}  // namespace algo
