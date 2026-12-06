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
#include "paths_flows.hpp"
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

// Max-flow = min-cut: enumerate every s-t cut of a small network.
static long long brute_force_min_cut(const algo::FlowNetwork& f, int s, int t) {
    long long best = algo::INF;
    const int n = f.n;
    for (int mask = 0; mask < (1 << n); ++mask) {
        if (!((mask >> s) & 1) || ((mask >> t) & 1)) continue;
        long long cut = 0;
        for (int u = 0; u < n; ++u)
            for (int e : f.out[u])
                if ((e % 2 == 0) && ((mask >> u) & 1) && !((mask >> f.arcs[e].to) & 1))
                    cut += f.arcs[e].cap;
        best = std::min(best, cut);
    }
    return best;
}

static void test_paths_flows() {
    std::mt19937 rng(11);
    // all shortest-path algorithms agree with Floyd–Warshall
    for (int t = 0; t < 200; ++t) {
        int n = 1 + static_cast<int>(rng() % 30);
        long long m = static_cast<long long>(rng() % (4 * n + 1));
        auto g = algo::random_weighted_graph(n, n > 1 ? m : 0, static_cast<unsigned>(t), 50);
        auto fw = algo::floyd_warshall(g);
        int src = static_cast<int>(rng() % n);
        CHECK(algo::dijkstra_heap(g, src) == fw[src], "dijkstra_heap vs Floyd-Warshall");
        CHECK(algo::dijkstra_array(g, src) == fw[src], "dijkstra_array vs Floyd-Warshall");
        CHECK(algo::bellman_ford(g, src) == fw[src], "bellman_ford vs Floyd-Warshall");
    }
    // negative edges without a cycle, then with a cycle
    algo::WGraph neg(4);
    neg.add_edge(0, 1, 4);
    neg.add_edge(0, 2, 5);
    neg.add_edge(2, 1, -3);
    neg.add_edge(1, 3, 1);
    CHECK((algo::bellman_ford(neg, 0) == std::vector<long long>{0, 2, 5, 3}), "negative edge");
    neg.add_edge(3, 2, -4);  // cycle 2 -> 1 -> 3 -> 2 of weight -6
    bool thrown = false;
    try { algo::bellman_ford(neg, 0); } catch (const std::runtime_error&) { thrown = true; }
    CHECK(thrown, "negative cycle detected");
    // worst-case instance really needs V rounds
    int rounds = 0;
    auto wc = algo::bellman_ford_worst_case(200, 3);
    auto d = algo::bellman_ford(wc, 0, &rounds);
    CHECK(rounds == 199 && d[1] == 199 && d[199] == 1, "Bellman-Ford worst case needs V - 1 rounds");
    CHECK(algo::dijkstra_heap(wc, 0) == d, "worst case: Dijkstra agrees");

    // max flow: Edmonds–Karp == Dinic == brute-force minimum cut
    for (int t = 0; t < 300; ++t) {
        int n = 2 + static_cast<int>(rng() % 9);
        auto f = algo::random_flow_network(n, static_cast<long long>(rng() % (3 * n)), static_cast<unsigned>(t), 20);
        int s = 0, sink = n - 1;
        long long cut = brute_force_min_cut(f, s, sink);
        CHECK(algo::edmonds_karp(f, s, sink) == cut, "Edmonds-Karp == min cut");
        CHECK(algo::dinic(f, s, sink) == cut, "Dinic == min cut");
    }
    // bipartite matching: both agree, and a perfect matching exists on a cycle-like network
    for (unsigned t = 0; t < 20; ++t) {
        auto f = algo::bipartite_matching_network(300, 3, t);
        long long aug = 0, ph = 0;
        long long a = algo::edmonds_karp(f, 0, 601, &aug), b = algo::dinic(f, 0, 601, &ph);
        CHECK(a == b && a == aug, "matching size: EK == Dinic == #augmentations");
        CHECK(ph <= 2 * 25 + 2, "Dinic phases within the O(sqrt V) bound");
    }
}

int main() {
    test_sorting();
    test_searching();
    test_graph();
    test_paths_flows();
    if (failures == 0) std::cout << "All C++ tests passed.\n";
    return failures == 0 ? 0 : 1;
}
