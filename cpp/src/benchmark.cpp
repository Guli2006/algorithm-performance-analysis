// benchmark.cpp
// Runs every algorithm on inputs of growing size and writes the measured
// runtimes as CSV to stdout:
//
//   category,algorithm,input,n,time_ns
//
// Each measurement is the MEDIAN of several repetitions, which is more robust
// to OS noise than the mean. Usage:
//
//   ./benchmark            # full run (takes a few minutes)
//   ./benchmark --quick    # small sizes, for CI / smoke testing
//   ./benchmark --section shortest_path --section max_flow   # only some parts
//   ./benchmark --counters results/cpp_counters.csv          # also write operation counts
//
// Sections: sorting, searching, graph, shortest_path, max_flow.
#include <algorithm>
#include <chrono>
#include <cstring>
#include <fstream>
#include <set>
#include <functional>
#include <iostream>
#include <random>
#include <string>
#include <vector>

#include "graph.hpp"
#include "paths_flows.hpp"
#include "searching.hpp"
#include "sorting.hpp"

using Clock = std::chrono::steady_clock;

namespace {

// Prevents the compiler from optimising away results we never use.
volatile long long g_sink = 0;

double median(std::vector<double> v) {
    std::sort(v.begin(), v.end());
    return v[v.size() / 2];
}

std::vector<int> make_input(const std::string& kind, std::size_t n, std::mt19937& rng) {
    std::vector<int> a(n);
    std::uniform_int_distribution<int> any(-1'000'000'000, 1'000'000'000);
    if (kind == "few_unique") {
        std::uniform_int_distribution<int> small(0, 9);
        for (auto& x : a) x = small(rng);
        return a;
    }
    for (auto& x : a) x = any(rng);
    if (kind == "sorted") std::sort(a.begin(), a.end());
    else if (kind == "reversed") std::sort(a.rbegin(), a.rend());
    else if (kind == "nearly_sorted") {
        std::sort(a.begin(), a.end());
        // Swap ~1% of random pairs.
        std::uniform_int_distribution<std::size_t> idx(0, n - 1);
        for (std::size_t s = 0; s < n / 100 + 1; ++s) std::swap(a[idx(rng)], a[idx(rng)]);
    }
    return a;
}

template <class F>
double time_ns(F&& f) {
    auto t0 = Clock::now();
    f();
    auto t1 = Clock::now();
    return std::chrono::duration<double, std::nano>(t1 - t0).count();
}

void emit(const char* cat, const std::string& alg, const std::string& input,
          std::size_t n, double ns) {
    std::cout << cat << ',' << alg << ',' << input << ',' << n << ','
              << static_cast<long long>(ns) << '\n';
}

}  // namespace

int main(int argc, char** argv) {
    bool quick = false;
    std::set<std::string> sections;
    std::string counters_path;
    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "--quick") == 0) quick = true;
        else if (std::strcmp(argv[i], "--section") == 0 && i + 1 < argc) sections.insert(argv[++i]);
        else if (std::strcmp(argv[i], "--counters") == 0 && i + 1 < argc) counters_path = argv[++i];
        else {
            std::cerr << "unknown argument " << argv[i] << '\n';
            return 2;
        }
    }
    auto want = [&](const char* s) { return sections.empty() || sections.count(s) > 0; };
    std::ofstream counters;
    if (!counters_path.empty()) {
        counters.open(counters_path);
        counters << "algorithm,input,vertices,n,counter,value\n";
    }
    const int reps = quick ? 3 : 5;
    std::mt19937 rng(42);  // fixed seed: results are reproducible

    std::cout << "category,algorithm,input,n,time_ns\n";

    // ---------------------------------------------------------------- sorting
    if (want("sorting")) {
    struct SortAlg {
        std::string name;
        std::function<void(std::vector<int>&)> fn;
        std::size_t max_n;  // quadratic algorithms are capped
    };
    const std::size_t quad_cap = quick ? 2048 : 32768;
    const std::size_t fast_cap = quick ? 16384 : (1u << 21);
    std::vector<SortAlg> sorts = {
        {"insertion_sort", algo::insertion_sort, quad_cap},
        {"selection_sort", algo::selection_sort, quad_cap},
        {"merge_sort", algo::merge_sort, fast_cap},
        {"quick_sort", algo::quick_sort, fast_cap},
        {"heap_sort", algo::heap_sort, fast_cap},
        {"radix_sort", algo::radix_sort, fast_cap},
        {"std_sort", [](std::vector<int>& v) { std::sort(v.begin(), v.end()); }, fast_cap},
    };
    const std::vector<std::string> inputs = {"random", "sorted", "reversed",
                                             "nearly_sorted", "few_unique"};

    for (const auto& input : inputs) {
        for (std::size_t n = 256; n <= fast_cap; n *= 2) {
            for (const auto& alg : sorts) {
                if (n > alg.max_n) continue;
                std::vector<double> samples;
                for (int r = 0; r < reps; ++r) {
                    auto data = make_input(input, n, rng);
                    samples.push_back(time_ns([&] { alg.fn(data); }));
                    if (!std::is_sorted(data.begin(), data.end())) {
                        std::cerr << "BUG: " << alg.name << " failed on " << input << '\n';
                        return 1;
                    }
                }
                emit("sorting", alg.name, input, n, median(samples));
            }
        }
    }

    }

    // -------------------------------------------------------------- searching
    if (want("searching")) {
    // Time per query, averaged over many queries (half hits, half misses).
    struct SearchAlg {
        std::string name;
        std::function<long(const std::vector<int>&, int)> fn;
        std::size_t max_n;
    };
    std::vector<SearchAlg> searches = {
        {"linear_search", algo::linear_search, quick ? 65536u : (1u << 20)},
        {"binary_search", algo::binary_search, quick ? 65536u : (1u << 24)},
        {"interpolation_search", algo::interpolation_search, quick ? 65536u : (1u << 24)},
        {"exponential_search", algo::exponential_search, quick ? 65536u : (1u << 24)},
    };
    const std::size_t search_cap = quick ? 65536 : (1u << 24);
    for (std::size_t n = 1024; n <= search_cap; n *= 4) {
        // Uniform values with even spacing -> good case for interpolation.
        std::vector<int> a(n);
        for (std::size_t i = 0; i < n; ++i) a[i] = static_cast<int>(2 * i);
        std::uniform_int_distribution<int> q(0, static_cast<int>(2 * n));
        std::vector<int> queries(2000);
        for (auto& x : queries) x = q(rng);
        for (const auto& alg : searches) {
            if (n > alg.max_n) continue;
            std::vector<double> samples;
            for (int r = 0; r < reps; ++r) {
                samples.push_back(time_ns([&] {
                    long long acc = 0;
                    for (int x : queries) acc += alg.fn(a, x);
                    g_sink += acc;
                }) / static_cast<double>(queries.size()));
            }
            emit("searching", alg.name, "uniform", n, median(samples));
        }
    }

    }

    // ----------------------------------------------------------------- graphs
    if (want("graph")) {
    // Sparse random graphs with average degree 8 (m = 4n).
    const std::size_t graph_cap = quick ? 16384 : (1u << 20);
    for (std::size_t n = 1024; n <= graph_cap; n *= 2) {
        auto g = algo::random_graph(static_cast<int>(n), 4LL * static_cast<long long>(n),
                                    static_cast<unsigned>(n));
        std::vector<double> bfs_t, dfs_t, cc_t;
        for (int r = 0; r < reps; ++r) {
            bfs_t.push_back(time_ns([&] { g_sink += algo::bfs(g, 0).back(); }));
            dfs_t.push_back(time_ns([&] { g_sink += algo::dfs_iterative(g, 0).size(); }));
            cc_t.push_back(time_ns([&] { g_sink += algo::connected_components(g); }));
        }
        // For graphs, "n" in the CSV is V + E, the natural input size.
        std::size_t size = n + static_cast<std::size_t>(g.edge_count());
        emit("graph", "bfs", "random_sparse", size, median(bfs_t));
        emit("graph", "dfs_iterative", "random_sparse", size, median(dfs_t));
        emit("graph", "connected_components", "random_sparse", size, median(cc_t));
    }
    }

    // --------------------------------------------------------- shortest paths
    // "n" in the CSV is again V + E. Bellman–Ford also reports how many passes
    // over the edges it needed before nothing changed.
    if (want("shortest_path")) {
        auto run_sp = [&](const algo::WGraph& g, const std::string& input, bool with_array,
                          bool with_bf) {
            const std::size_t size = static_cast<std::size_t>(g.n + g.edge_count());
            std::vector<double> th, ta, tb;
            int rounds = 0;
            for (int r = 0; r < reps; ++r) {
                th.push_back(time_ns([&] { g_sink += algo::dijkstra_heap(g, 0).back(); }));
                if (with_array) ta.push_back(time_ns([&] { g_sink += algo::dijkstra_array(g, 0).back(); }));
                if (with_bf) tb.push_back(time_ns([&] { g_sink += algo::bellman_ford(g, 0, &rounds).back(); }));
            }
            emit("shortest_path", "dijkstra_heap", input, size, median(th));
            if (with_array) emit("shortest_path", "dijkstra_array", input, size, median(ta));
            if (with_bf) {
                emit("shortest_path", "bellman_ford", input, size, median(tb));
                if (counters.is_open())
                    counters << "bellman_ford," << input << ',' << g.n << ',' << size << ",rounds," << rounds << '\n';
            }
        };
        const int sp_cap = quick ? 16384 : (1 << 20);
        const int array_cap = quick ? 4096 : (1 << 14);
        for (int n = 1024; n <= sp_cap; n *= 2)
            run_sp(algo::random_weighted_graph(n, 4LL * n, static_cast<unsigned>(n)), "random_sparse",
                   n <= array_cap, true);
        const int dense_cap = quick ? 512 : 4096;
        for (int n = 128; n <= dense_cap; n *= 2)
            run_sp(algo::dense_weighted_graph(n, 0.5, static_cast<unsigned>(n)), "dense", true, true);
        const int chain_cap = quick ? 1024 : 8192;
        for (int n = 256; n <= chain_cap; n *= 2)
            run_sp(algo::bellman_ford_worst_case(n, static_cast<unsigned>(n)), "worst_case_chain", false, true);
    }

    // --------------------------------------------------------------- max flow
    // Unit-capacity bipartite matching networks, L vertices per side, 3 random
    // neighbours per left vertex. "n" = V + E of the flow network.
    if (want("max_flow")) {
        const int dinic_cap = quick ? 4096 : (1 << 17);
        const int ek_cap = quick ? 2048 : (1 << 14);
        for (int L = 512; L <= dinic_cap; L *= 2) {
            auto f = algo::bipartite_matching_network(L, 3, static_cast<unsigned>(L));
            const int s = 0, t = 2 * L + 1;
            const std::size_t size = static_cast<std::size_t>(f.n + f.arc_count());
            std::vector<double> td, te;
            long long phases = 0, paths = 0, flow_d = 0, flow_e = -1;
            for (int r = 0; r < reps; ++r) {
                td.push_back(time_ns([&] { flow_d = algo::dinic(f, s, t, &phases); }));
                if (L <= ek_cap) te.push_back(time_ns([&] { flow_e = algo::edmonds_karp(f, s, t, &paths); }));
            }
            if (L <= ek_cap && flow_d != flow_e) {
                std::cerr << "BUG: Dinic and Edmonds-Karp disagree\n";
                return 1;
            }
            g_sink += flow_d;
            emit("max_flow", "dinic", "bipartite_matching", size, median(td));
            if (counters.is_open())
                counters << "dinic,bipartite_matching," << f.n << ',' << size << ",phases," << phases << '\n';
            if (L <= ek_cap) {
                emit("max_flow", "edmonds_karp", "bipartite_matching", size, median(te));
                if (counters.is_open())
                    counters << "edmonds_karp,bipartite_matching," << f.n << ',' << size
                             << ",augmenting_paths," << paths << '\n';
            }
        }
    }

    return 0;
}
