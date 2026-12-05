// graph.hpp
// Adjacency-list graph and traversal algorithms.
//
//   bfs            : O(V + E), returns hop distances from the source
//   dfs_iterative  : O(V + E), returns visiting order (explicit stack, no
//                    recursion-depth limit on large graphs)
//   connected_components : O(V + E) using BFS
//   topological_sort     : O(V + E), Kahn's algorithm (directed graphs)
#pragma once

#include <queue>
#include <random>
#include <stack>
#include <vector>

namespace algo {

struct Graph {
    int n = 0;
    bool directed = false;
    std::vector<std::vector<int>> adj;

    explicit Graph(int vertices, bool is_directed = false)
        : n(vertices), directed(is_directed), adj(vertices) {}

    void add_edge(int u, int v) {
        adj[u].push_back(v);
        if (!directed) adj[v].push_back(u);
    }

    long long edge_count() const {
        long long m = 0;
        for (const auto& nb : adj) m += static_cast<long long>(nb.size());
        return directed ? m : m / 2;
    }
};

// Erdős–Rényi style G(n, m): m random edges (self-loops skipped).
inline Graph random_graph(int n, long long m, unsigned seed, bool directed = false) {
    Graph g(n, directed);
    std::mt19937 rng(seed);
    std::uniform_int_distribution<int> pick(0, n - 1);
    for (long long added = 0; added < m;) {
        int u = pick(rng), v = pick(rng);
        if (u == v) continue;
        g.add_edge(u, v);
        ++added;
    }
    return g;
}

inline std::vector<int> bfs(const Graph& g, int src) {
    std::vector<int> dist(g.n, -1);
    std::queue<int> q;
    dist[src] = 0;
    q.push(src);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : g.adj[u]) {
            if (dist[v] == -1) {
                dist[v] = dist[u] + 1;
                q.push(v);
            }
        }
    }
    return dist;
}

inline std::vector<int> dfs_iterative(const Graph& g, int src) {
    std::vector<int> order;
    std::vector<char> seen(g.n, 0);
    std::stack<int> st;
    st.push(src);
    while (!st.empty()) {
        int u = st.top();
        st.pop();
        if (seen[u]) continue;
        seen[u] = 1;
        order.push_back(u);
        // Push in reverse so neighbours are visited in adjacency order.
        for (auto it = g.adj[u].rbegin(); it != g.adj[u].rend(); ++it)
            if (!seen[*it]) st.push(*it);
    }
    return order;
}

inline int connected_components(const Graph& g) {
    std::vector<char> seen(g.n, 0);
    int components = 0;
    std::queue<int> q;
    for (int s = 0; s < g.n; ++s) {
        if (seen[s]) continue;
        ++components;
        seen[s] = 1;
        q.push(s);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (int v : g.adj[u])
                if (!seen[v]) { seen[v] = 1; q.push(v); }
        }
    }
    return components;
}

// Returns an empty vector if the graph contains a cycle.
inline std::vector<int> topological_sort(const Graph& g) {
    std::vector<int> indeg(g.n, 0), order;
    for (int u = 0; u < g.n; ++u)
        for (int v : g.adj[u]) ++indeg[v];
    std::queue<int> q;
    for (int u = 0; u < g.n; ++u)
        if (indeg[u] == 0) q.push(u);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        order.push_back(u);
        for (int v : g.adj[u])
            if (--indeg[v] == 0) q.push(v);
    }
    if (static_cast<int>(order.size()) != g.n) order.clear();
    return order;
}

}  // namespace algo
