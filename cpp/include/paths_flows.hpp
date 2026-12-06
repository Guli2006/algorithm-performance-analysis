// paths_flows.hpp
// Weighted shortest paths and maximum flow.
//
//   dijkstra_heap   : binary heap with lazy deletion          O((V + E) log V)
//   dijkstra_array  : linear scan for the closest vertex      O(V^2 + E)
//   bellman_ford    : stops after the first round without a
//                     relaxation; detects negative cycles     O(V E) worst case
//   edmonds_karp    : shortest (BFS) augmenting paths         O(V E^2)
//   dinic           : BFS level graph + blocking flow (DFS
//                     with current-arc pointers)              O(V^2 E); O(E sqrt V)
//                                                             on unit-capacity
//                                                             bipartite networks
// Every algorithm can report an operation counter (rounds, augmenting paths,
// phases), so measured work can be compared with the bound, not only time.
#pragma once

#include <algorithm>
#include <cstdint>
#include <limits>
#include <queue>
#include <random>
#include <stdexcept>
#include <utility>
#include <vector>

namespace algo {

// ------------------------------------------------------------ shortest paths

struct WEdge {
    int to;
    int w;
};

struct WGraph {
    int n = 0;
    std::vector<std::vector<WEdge>> adj;  // directed
    explicit WGraph(int vertices) : n(vertices), adj(vertices) {}
    void add_edge(int u, int v, int w) { adj[u].push_back({v, w}); }
    long long edge_count() const {
        long long m = 0;
        for (const auto& a : adj) m += static_cast<long long>(a.size());
        return m;
    }
};

constexpr long long INF = std::numeric_limits<long long>::max() / 4;

// Directed G(n, m) with integer weights uniform in [1, max_w].
inline WGraph random_weighted_graph(int n, long long m, unsigned seed, int max_w = 1000) {
    WGraph g(n);
    std::mt19937 rng(seed);
    std::uniform_int_distribution<int> pick(0, n - 1), weight(1, max_w);
    for (long long added = 0; added < m;) {
        int u = pick(rng), v = pick(rng);
        if (u == v) continue;
        g.add_edge(u, v, weight(rng));
        ++added;
    }
    return g;
}

// Dense directed graph: every ordered pair is an edge with probability p.
inline WGraph dense_weighted_graph(int n, double p, unsigned seed, int max_w = 1000) {
    WGraph g(n);
    std::mt19937 rng(seed);
    std::bernoulli_distribution coin(p);
    std::uniform_int_distribution<int> weight(1, max_w);
    for (int u = 0; u < n; ++u)
        for (int v = 0; v < n; ++v)
            if (u != v && coin(rng)) g.add_edge(u, v, weight(rng));
    return g;
}

// Worst case for Bellman–Ford (which scans vertices in index order): the
// shortest-path tree is the path 0 -> n-1 -> n-2 -> ... -> 1, which runs
// "against" the scan order, so each round settles only one more vertex and
// V - 1 rounds are needed. Extra random edges with weight 10n keep E ~ 4V
// without creating shortcuts.
inline WGraph bellman_ford_worst_case(int n, unsigned seed) {
    WGraph g(n);
    std::mt19937 rng(seed);
    std::uniform_int_distribution<int> pick(0, n - 1);
    if (n > 1) g.add_edge(0, n - 1, 1);
    for (int i = n - 1; i > 1; --i) g.add_edge(i, i - 1, 1);
    for (int k = 0; k < 3 * n; ++k) {
        int u = pick(rng), v = pick(rng);
        if (u != v) g.add_edge(u, v, 10 * n);
    }
    return g;
}

inline std::vector<long long> dijkstra_heap(const WGraph& g, int src) {
    std::vector<long long> dist(g.n, INF);
    using Item = std::pair<long long, int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<Item>> pq;
    dist[src] = 0;
    pq.push({0, src});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d != dist[u]) continue;  // stale entry (lazy deletion)
        for (const auto& e : g.adj[u]) {
            long long nd = d + e.w;
            if (nd < dist[e.to]) {
                dist[e.to] = nd;
                pq.push({nd, e.to});
            }
        }
    }
    return dist;
}

inline std::vector<long long> dijkstra_array(const WGraph& g, int src) {
    std::vector<long long> dist(g.n, INF);
    std::vector<char> done(g.n, 0);
    dist[src] = 0;
    for (int it = 0; it < g.n; ++it) {
        int u = -1;
        for (int v = 0; v < g.n; ++v)
            if (!done[v] && (u < 0 || dist[v] < dist[u])) u = v;
        if (u < 0 || dist[u] == INF) break;
        done[u] = 1;
        for (const auto& e : g.adj[u])
            if (dist[u] + e.w < dist[e.to]) dist[e.to] = dist[u] + e.w;
    }
    return dist;
}

// Returns distances; throws std::runtime_error on a reachable negative cycle.
// `rounds` (optional) receives the number of passes over the edge list.
inline std::vector<long long> bellman_ford(const WGraph& g, int src, int* rounds = nullptr) {
    std::vector<long long> dist(g.n, INF);
    dist[src] = 0;
    int r = 0;
    bool changed = true;
    for (; r < g.n && changed; ++r) {
        changed = false;
        for (int u = 0; u < g.n; ++u) {
            if (dist[u] == INF) continue;
            for (const auto& e : g.adj[u])
                if (dist[u] + e.w < dist[e.to]) {
                    dist[e.to] = dist[u] + e.w;
                    changed = true;
                }
        }
    }
    if (rounds) *rounds = r;
    if (changed) throw std::runtime_error("negative cycle reachable from the source");
    return dist;
}

// Reference: Floyd–Warshall, O(V^3). Used by the tests only.
inline std::vector<std::vector<long long>> floyd_warshall(const WGraph& g) {
    std::vector<std::vector<long long>> d(g.n, std::vector<long long>(g.n, INF));
    for (int u = 0; u < g.n; ++u) {
        d[u][u] = 0;
        for (const auto& e : g.adj[u]) d[u][e.to] = std::min<long long>(d[u][e.to], e.w);
    }
    for (int k = 0; k < g.n; ++k)
        for (int i = 0; i < g.n; ++i)
            if (d[i][k] < INF)
                for (int j = 0; j < g.n; ++j)
                    if (d[k][j] < INF) d[i][j] = std::min(d[i][j], d[i][k] + d[k][j]);
    return d;
}

// ----------------------------------------------------------------- max flow

// Residual network stored as paired arcs: arc e and e ^ 1 are reverses.
struct FlowNetwork {
    struct Arc {
        int to;
        long long cap;
    };
    int n;
    std::vector<Arc> arcs;
    std::vector<std::vector<int>> out;
    explicit FlowNetwork(int vertices) : n(vertices), out(vertices) {}
    void add_arc(int u, int v, long long cap) {
        out[u].push_back(static_cast<int>(arcs.size()));
        arcs.push_back({v, cap});
        out[v].push_back(static_cast<int>(arcs.size()));
        arcs.push_back({u, 0});
    }
    long long arc_count() const { return static_cast<long long>(arcs.size() / 2); }
};

// Unit-capacity bipartite matching network: source 0, left 1..L, right
// L+1..2L, sink 2L+1; every left vertex gets `deg` random right neighbours.
inline FlowNetwork bipartite_matching_network(int L, int deg, unsigned seed) {
    FlowNetwork f(2 * L + 2);
    const int s = 0, t = 2 * L + 1;
    std::mt19937 rng(seed);
    std::uniform_int_distribution<int> pick(0, L - 1);
    for (int i = 1; i <= L; ++i) {
        f.add_arc(s, i, 1);
        f.add_arc(L + i, t, 1);
        for (int k = 0; k < deg; ++k) f.add_arc(i, L + 1 + pick(rng), 1);
    }
    return f;
}

// Random directed network with capacities in [1, max_cap]; s = 0, t = n-1.
inline FlowNetwork random_flow_network(int n, long long m, unsigned seed, int max_cap = 100) {
    FlowNetwork f(n);
    std::mt19937 rng(seed);
    std::uniform_int_distribution<int> pick(0, n - 1), cap(1, max_cap);
    for (long long added = 0; added < m;) {
        int u = pick(rng), v = pick(rng);
        if (u == v) continue;
        f.add_arc(u, v, cap(rng));
        ++added;
    }
    return f;
}

// Both algorithms work on a copy, so the same network can be reused.
inline long long edmonds_karp(FlowNetwork f, int s, int t, long long* augmentations = nullptr) {
    long long flow = 0, paths = 0;
    std::vector<int> via(f.n);
    std::vector<int> q(f.n);
    while (true) {
        std::fill(via.begin(), via.end(), -1);
        via[s] = -2;
        int head = 0, tail = 0;
        q[tail++] = s;
        while (head < tail && via[t] == -1) {
            int u = q[head++];
            for (int e : f.out[u]) {
                int v = f.arcs[e].to;
                if (via[v] == -1 && f.arcs[e].cap > 0) {
                    via[v] = e;
                    q[tail++] = v;
                }
            }
        }
        if (via[t] == -1) break;
        long long push = INF;
        for (int v = t; v != s; v = f.arcs[via[v] ^ 1].to) push = std::min(push, f.arcs[via[v]].cap);
        for (int v = t; v != s; v = f.arcs[via[v] ^ 1].to) {
            f.arcs[via[v]].cap -= push;
            f.arcs[via[v] ^ 1].cap += push;
        }
        flow += push;
        ++paths;
    }
    if (augmentations) *augmentations = paths;
    return flow;
}

inline long long dinic(FlowNetwork f, int s, int t, long long* phases = nullptr) {
    long long flow = 0, ph = 0;
    std::vector<int> level(f.n), it(f.n), q(f.n);
    // iterative DFS state
    std::vector<int> stack_v, stack_e;
    while (true) {
        std::fill(level.begin(), level.end(), -1);
        level[s] = 0;
        int head = 0, tail = 0;
        q[tail++] = s;
        while (head < tail) {
            int u = q[head++];
            for (int e : f.out[u]) {
                int v = f.arcs[e].to;
                if (level[v] < 0 && f.arcs[e].cap > 0) {
                    level[v] = level[u] + 1;
                    q[tail++] = v;
                }
            }
        }
        if (level[t] < 0) break;
        ++ph;
        std::fill(it.begin(), it.end(), 0);
        // blocking flow: repeated DFS from s along level-increasing arcs
        while (true) {
            stack_v.assign(1, s);
            stack_e.clear();
            bool found = false;
            while (!stack_v.empty()) {
                int u = stack_v.back();
                if (u == t) {
                    found = true;
                    break;
                }
                bool advanced = false;
                for (int& i = it[u]; i < static_cast<int>(f.out[u].size()); ++i) {
                    int e = f.out[u][i];
                    int v = f.arcs[e].to;
                    if (f.arcs[e].cap > 0 && level[v] == level[u] + 1) {
                        stack_v.push_back(v);
                        stack_e.push_back(e);
                        advanced = true;
                        break;
                    }
                }
                if (!advanced) {  // dead end: retreat and skip this arc next time
                    stack_v.pop_back();
                    if (!stack_e.empty()) {
                        stack_e.pop_back();
                        ++it[stack_v.back()];
                    }
                }
            }
            if (!found) break;
            long long push = INF;
            for (int e : stack_e) push = std::min(push, f.arcs[e].cap);
            for (int e : stack_e) {
                f.arcs[e].cap -= push;
                f.arcs[e ^ 1].cap += push;
            }
            flow += push;
        }
    }
    if (phases) *phases = ph;
    return flow;
}

}  // namespace algo
