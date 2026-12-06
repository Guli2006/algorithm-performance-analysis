import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from algorithms.graph_traversal import bfs, connected_components, dfs, random_graph  # noqa: E402
from algorithms.searching import ALL_SEARCHES  # noqa: E402
from algorithms.sorting import ALL_SORTS  # noqa: E402

EDGE_CASES = [[], [1], [2, 1], [3, 3, 3], [5, -2, 0, -2, 9], list(range(50, 0, -1))]


def random_cases(count=100, seed=1):
    rng = random.Random(seed)
    return [[rng.randint(-500, 500) for _ in range(rng.randint(0, 200))] for _ in range(count)]


@pytest.mark.parametrize("name", list(ALL_SORTS))
def test_sorts_match_builtin(name):
    fn = ALL_SORTS[name]
    for case in EDGE_CASES + random_cases():
        original = list(case)
        assert fn(case) == sorted(case)
        assert case == original, "input must not be mutated"


@pytest.mark.parametrize("name", list(ALL_SEARCHES))
def test_searches(name):
    fn = ALL_SEARCHES[name]
    a = list(range(0, 300, 3))
    for x in range(-3, 305):
        expected = x // 3 if (0 <= x < 300 and x % 3 == 0) else -1
        assert fn(a, x) == expected
    assert fn([], 5) == -1


def test_bfs_dfs_components():
    adj = [[1], [0, 2], [1], []]  # path 0-1-2 plus isolated 3
    assert bfs(adj, 0) == [0, 1, 2, -1]
    assert dfs(adj, 0) == [0, 1, 2]
    assert connected_components(adj) == 2


def test_random_graph_edge_count():
    adj = random_graph(100, 400, seed=3)
    assert sum(len(nb) for nb in adj) == 800
    assert all(u not in nb for u, nb in enumerate(adj))  # no self-loops


# ------------------------------------------------- shortest paths and max flow
from itertools import product  # noqa: E402

from algorithms.paths_flows import (  # noqa: E402
    NegativeCycleError, bellman_ford, bellman_ford_worst_case, bipartite_matching_network,
    dijkstra_array, dijkstra_heap, dinic, edmonds_karp, floyd_warshall, random_flow_network,
    random_weighted_graph)


@pytest.mark.parametrize("seed", range(40))
def test_shortest_paths_agree_with_floyd_warshall(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 25)
    adj = random_weighted_graph(n, rng.randint(0, 4 * n) if n > 1 else 0, seed=seed, max_w=50)
    fw = floyd_warshall(adj)
    src = rng.randrange(n)
    assert dijkstra_heap(adj, src) == fw[src]
    assert dijkstra_array(adj, src) == fw[src]
    assert bellman_ford(adj, src) == fw[src]


def test_bellman_ford_negative_edges_and_cycle():
    adj = [[(1, 4), (2, 5)], [(3, 1)], [(1, -3)], []]
    assert bellman_ford(adj, 0) == [0, 2, 5, 3]
    adj[3].append((2, -4))
    with pytest.raises(NegativeCycleError):
        bellman_ford(adj, 0)


def test_bellman_ford_worst_case_needs_v_minus_1_rounds():
    adj = bellman_ford_worst_case(150, seed=2)
    stats = {}
    d = bellman_ford(adj, 0, stats)
    assert stats["rounds"] == 149 and d[1] == 149 and d[149] == 1
    assert dijkstra_heap(adj, 0) == d


def brute_force_min_cut(f, s, t):
    best = INF_CUT = float("inf")
    for side in product([0, 1], repeat=f.n):
        if side[s] != 1 or side[t] != 0:
            continue
        cut = sum(f.cap[e] for u in range(f.n) for e in f.out[u]
                  if e % 2 == 0 and side[u] == 1 and side[f.to[e]] == 0)
        best = min(best, cut)
    return best if best != INF_CUT else 0


@pytest.mark.parametrize("seed", range(60))
def test_max_flow_equals_min_cut(seed):
    rng = random.Random(seed)
    n = rng.randint(2, 9)
    f = random_flow_network(n, rng.randint(0, 3 * n), seed=seed, max_cap=20)
    cut = brute_force_min_cut(f, 0, n - 1)
    assert edmonds_karp(f, 0, n - 1) == cut
    assert dinic(f, 0, n - 1) == cut


def test_matching_network():
    f = bipartite_matching_network(200, 3, seed=5)
    s1, s2 = {}, {}
    a, b = edmonds_karp(f, 0, 401, s1), dinic(f, 0, 401, s2)
    assert a == b == s1["augmenting_paths"]
    assert s2["phases"] <= 2 * int(402 ** 0.5) + 2
