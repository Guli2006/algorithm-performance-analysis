// searching.hpp
// Search algorithms over a std::vector<int>. All return the index of the
// target or -1 if it is not present.
//
//   linear_search        : O(n), works on unsorted data
//   binary_search        : O(log n), requires sorted data
//   interpolation_search : O(log log n) expected on uniformly distributed
//                          sorted data, O(n) worst case
//   exponential_search   : O(log i) where i is the target position;
//                          useful for unbounded / very large arrays
#pragma once

#include <algorithm>
#include <vector>

namespace algo {

inline long linear_search(const std::vector<int>& a, int target) {
    for (std::size_t i = 0; i < a.size(); ++i)
        if (a[i] == target) return static_cast<long>(i);
    return -1;
}

inline long binary_search(const std::vector<int>& a, int target) {
    long lo = 0, hi = static_cast<long>(a.size()) - 1;
    while (lo <= hi) {
        long mid = lo + (hi - lo) / 2;  // avoids overflow of (lo + hi)
        if (a[mid] == target) return mid;
        if (a[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}

inline long interpolation_search(const std::vector<int>& a, int target) {
    long lo = 0, hi = static_cast<long>(a.size()) - 1;
    while (lo <= hi && target >= a[lo] && target <= a[hi]) {
        if (a[hi] == a[lo]) return a[lo] == target ? lo : -1;
        // Estimate position assuming values are spread uniformly.
        long pos = lo + static_cast<long>(
            (static_cast<double>(target) - a[lo]) * (hi - lo) /
            (static_cast<double>(a[hi]) - a[lo]));
        if (a[pos] == target) return pos;
        if (a[pos] < target) lo = pos + 1;
        else hi = pos - 1;
    }
    return -1;
}

inline long exponential_search(const std::vector<int>& a, int target) {
    if (a.empty()) return -1;
    if (a[0] == target) return 0;
    std::size_t bound = 1;
    while (bound < a.size() && a[bound] < target) bound *= 2;
    // Binary search inside [bound/2, min(bound, n-1)].
    long lo = static_cast<long>(bound / 2);
    long hi = static_cast<long>(std::min(bound, a.size() - 1));
    while (lo <= hi) {
        long mid = lo + (hi - lo) / 2;
        if (a[mid] == target) return mid;
        if (a[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}

}  // namespace algo
