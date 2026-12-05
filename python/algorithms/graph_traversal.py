"""Graph traversal on adjacency lists (list of lists of ints)."""
from __future__ import annotations

import random
from collections import deque
from typing import List

AdjList = List[List[int]]


def random_graph(n: int, m: int, seed: int = 0) -> AdjList:
    """Undirected random graph with n vertices and m edges (no self-loops)."""
    rng = random.Random(seed)
    adj: AdjList = [[] for _ in range(n)]
    added = 0
    while added < m:
        u, v = rng.randrange(n), rng.randrange(n)
        if u == v:
            continue
        adj[u].append(v)
        adj[v].append(u)
        added += 1
    return adj


def bfs(adj: AdjList, src: int) -> List[int]:
    """Hop distance from src to every vertex (-1 if unreachable). O(V + E)."""
    dist = [-1] * len(adj)
    dist[src] = 0
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def dfs(adj: AdjList, src: int) -> List[int]:
    """Visiting order of an iterative DFS. O(V + E)."""
    seen = [False] * len(adj)
    order: List[int] = []
    stack = [src]
    while stack:
        u = stack.pop()
        if seen[u]:
            continue
        seen[u] = True
        order.append(u)
        stack.extend(v for v in reversed(adj[u]) if not seen[v])
    return order


def connected_components(adj: AdjList) -> int:
    seen = [False] * len(adj)
    count = 0
    for s in range(len(adj)):
        if seen[s]:
            continue
        count += 1
        seen[s] = True
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    q.append(v)
    return count
