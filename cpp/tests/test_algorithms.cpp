// test_algorithms.cpp
// Lightweight self-contained tests (no external framework needed).
// Every sorting algorithm is checked against std::sort on many random and
// edge-case inputs; search algorithms are checked against each other.
#include <algorithm>
#include <iostream>
#include <random>
#include <string>
#include <vector>

#include "graph.hpp"
#include "searching.hpp"
#include "sorting.hpp"

static int failures = 0;

#define CHECK(cond, msg)                                              \
    do {                                                              \
        if (!(cond)) {                                                \
            ++failures;                                               \
            std::cerr << "FAIL: " << msg << " (" #cond ")\n";         \
        }                                                             \
    } while (0)

using SortFn = void (*)(std::vector<int>&);

static void test_sorting() {
    const std::vector<std::pair<std::string, SortFn>> algs = {
        {"insertion", algo::insertion_sort}, {"selection", algo::selection_sort},
        {"merge", algo::merge_sort},         {"quick", algo::quick_sort},
        {"heap", algo::heap_sort},           {"counting", algo::counting_sort},
        {"radix", algo::radix_sort},
    };
    std::vector<std::vector<int>> cases = {
        {}, {1}, {2, 1}, {1, 1, 1}, {5, -3, 0, -3, 7}, {INT32_MAX, INT32_MIN, 0},
    };
    std::mt19937 rng(7);
    for (int t = 0; t < 200; ++t) {
        std::uniform_int_distribution<int> len(0, 300), val(-1000, 1000);
        std::vector<int> v(len(rng));
        for (auto& x : v) x = val(rng);
        cases.push_back(v);
    }
    for (const auto& [name, fn] : algs) {
        for (const auto& c : cases) {
            // counting sort allocates (max - min) buckets; skip the huge-range case
            if (name == "counting" && c.size() == 3 && c[0] == INT32_MAX) continue;
            auto got = c, want = c;
            fn(got);
            std::sort(want.begin(), want.end());
            CHECK(got == want, name + " sort on input of size " + std::to_string(c.size()));
        }
    }
}

static void test_searching() {
    std::vector<int> a;
    for (int i = 0; i < 1000; ++i) a.push_back(3 * i);
    for (int x = -5; x < 3005; ++x) {
        long expected = (x >= 0 && x % 3 == 0 && x < 3000) ? x / 3 : -1;
        CHECK(algo::linear_search(a, x) == expected, "linear " + std::to_string(x));
        CHECK(algo::binary_search(a, x) == expected, "binary " + std::to_string(x));
        CHECK(algo::interpolation_search(a, x) == expected, "interp " + std::to_string(x));
        CHECK(algo::exponential_search(a, x) == expected, "expo " + std::to_string(x));
    }
    std::vector<int> empty;
    CHECK(algo::binary_search(empty, 1) == -1, "binary on empty");
    CHECK(algo::exponential_search(empty, 1) == -1, "expo on empty");
}

static void test_graph() {
    // Path 0-1-2-3 plus isolated vertex 4.
    algo::Graph g(5);
    g.add_edge(0, 1);
    g.add_edge(1, 2);
    g.add_edge(2, 3);
    auto d = algo::bfs(g, 0);
    CHECK(d[3] == 3, "bfs distance along path");
    CHECK(d[4] == -1, "bfs unreachable vertex");
    CHECK(algo::connected_components(g) == 2, "two components");
    CHECK(algo::dfs_iterative(g, 0).size() == 4, "dfs visits component");

    algo::Graph dag(4, true);
    dag.add_edge(0, 1);
    dag.add_edge(0, 2);
    dag.add_edge(1, 3);
    dag.add_edge(2, 3);
    auto topo = algo::topological_sort(dag);
    CHECK(topo.size() == 4 && topo.front() == 0 && topo.back() == 3, "topological order");

    algo::Graph cyc(3, true);
    cyc.add_edge(0, 1);
    cyc.add_edge(1, 2);
    cyc.add_edge(2, 0);
    CHECK(algo::topological_sort(cyc).empty(), "cycle detected");
}

int main() {
    test_sorting();
    test_searching();
    test_graph();
    if (failures == 0) std::cout << "All C++ tests passed.\n";
    return failures == 0 ? 0 : 1;
}
