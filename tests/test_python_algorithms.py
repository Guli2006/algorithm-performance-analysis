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
