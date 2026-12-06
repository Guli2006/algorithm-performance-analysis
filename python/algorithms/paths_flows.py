"""Weighted shortest paths and maximum flow (same algorithms as paths_flows.hpp).

Graphs are adjacency lists ``adj[u] = [(v, w), ...]`` (directed).
Flow networks are ``FlowNetwork`` objects with paired residual arcs.
"""
from __future__ import annotations

import heapq
import random
from typing import List, Optional, Tuple

INF = float("inf")
WAdj = List[List[Tuple[int, int]]]


# ------------------------------------------------------------- generators

def random_weighted_graph(n: int, m: int, seed: int = 0, max_w: int = 1000) -> WAdj:
    rng = random.Random(seed)
    adj: WAdj = [[] for _ in range(n)]
    added = 0
    while added < m:
        u, v = rng.randrange(n), rng.randrange(n)
        if u == v:
            continue
        adj[u].append((v, rng.randint(1, max_w)))
        added += 1
    return adj


def dense_weighted_graph(n: int, p: float = 0.5, seed: int = 0, max_w: int = 1000) -> WAdj:
    rng = random.Random(seed)
    return [[(v, rng.randint(1, max_w)) for v in range(n) if v != u and rng.random() < p]
            for u in range(n)]


def bellman_ford_worst_case(n: int, seed: int = 0) -> WAdj:
    """Shortest-path tree 0 -> n-1 -> n-2 -> ... -> 1 runs against the scan order."""
    rng = random.Random(seed)
    adj: WAdj = [[] for _ in range(n)]
    if n > 1:
        adj[0].append((n - 1, 1))
    for i in range(n - 1, 1, -1):
        adj[i].append((i - 1, 1))
    for _ in range(3 * n):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            adj[u].append((v, 10 * n))
    return adj


# --------------------------------------------------------- shortest paths

def dijkstra_heap(adj: WAdj, src: int) -> List[float]:
    """Binary heap (heapq) with lazy deletion. O((V + E) log V)."""
    dist = [INF] * len(adj)
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def dijkstra_array(adj: WAdj, src: int) -> List[float]:
    """Linear scan for the closest unfinished vertex. O(V^2 + E)."""
    n = len(adj)
    dist = [INF] * n
    done = [False] * n
    dist[src] = 0
    for _ in range(n):
        u, best = -1, INF
        for v in range(n):
            if not done[v] and dist[v] < best:
                u, best = v, dist[v]
        if u < 0:
            break
        done[u] = True
        for v, w in adj[u]:
            if best + w < dist[v]:
                dist[v] = best + w
    return dist


class NegativeCycleError(ValueError):
    pass


def bellman_ford(adj: WAdj, src: int, stats: Optional[dict] = None) -> List[float]:
    """Stops after the first pass without a relaxation. O(V E) worst case."""
    n = len(adj)
    dist = [INF] * n
    dist[src] = 0
    rounds, changed = 0, True
    while changed and rounds < n:
        changed = False
        rounds += 1
        for u in range(n):
            du = dist[u]
            if du == INF:
                continue
            for v, w in adj[u]:
                if du + w < dist[v]:
                    dist[v] = du + w
                    changed = True
    if stats is not None:
        stats["rounds"] = rounds
    if changed:
        raise NegativeCycleError("negative cycle reachable from the source")
    return dist


def floyd_warshall(adj: WAdj) -> List[List[float]]:
    n = len(adj)
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u in range(n):
        for v, w in adj[u]:
            d[u][v] = min(d[u][v], w)
    for k in range(n):
        dk = d[k]
        for i in range(n):
            dik = d[i][k]
            if dik == INF:
                continue
            di = d[i]
            for j in range(n):
                if dik + dk[j] < di[j]:
                    di[j] = dik + dk[j]
    return d


# --------------------------------------------------------------- max flow

class FlowNetwork:
    """Arc e and e ^ 1 are each other's reverse."""

    def __init__(self, n: int):
        self.n = n
        self.to: List[int] = []
        self.cap: List[int] = []
        self.out: List[List[int]] = [[] for _ in range(n)]

    def add_arc(self, u: int, v: int, c: int) -> None:
        self.out[u].append(len(self.to))
        self.to.append(v)
        self.cap.append(c)
        self.out[v].append(len(self.to))
        self.to.append(u)
        self.cap.append(0)

    def arc_count(self) -> int:
        return len(self.to) // 2


def bipartite_matching_network(L: int, deg: int = 3, seed: int = 0) -> FlowNetwork:
    rng = random.Random(seed)
    f = FlowNetwork(2 * L + 2)
    s, t = 0, 2 * L + 1
    for i in range(1, L + 1):
        f.add_arc(s, i, 1)
        f.add_arc(L + i, t, 1)
        for _ in range(deg):
            f.add_arc(i, L + 1 + rng.randrange(L), 1)
    return f


def random_flow_network(n: int, m: int, seed: int = 0, max_cap: int = 100) -> FlowNetwork:
    rng = random.Random(seed)
    f = FlowNetwork(n)
    added = 0
    while added < m:
        u, v = rng.randrange(n), rng.randrange(n)
        if u == v:
            continue
        f.add_arc(u, v, rng.randint(1, max_cap))
        added += 1
    return f


def edmonds_karp(f: FlowNetwork, s: int, t: int, stats: Optional[dict] = None) -> int:
    """Shortest augmenting paths found by BFS. O(V E^2). Does not modify f."""
    cap, to, out = list(f.cap), f.to, f.out
    flow = paths = 0
    while True:
        via = [-1] * f.n
        via[s] = -2
        queue = [s]
        head = 0
        while head < len(queue) and via[t] == -1:
            u = queue[head]
            head += 1
            for e in out[u]:
                v = to[e]
                if via[v] == -1 and cap[e] > 0:
                    via[v] = e
                    queue.append(v)
        if via[t] == -1:
            break
        push, v = INF, t
        while v != s:
            e = via[v]
            push = min(push, cap[e])
            v = to[e ^ 1]
        v = t
        while v != s:
            e = via[v]
            cap[e] -= push
            cap[e ^ 1] += push
            v = to[e ^ 1]
        flow += push
        paths += 1
    if stats is not None:
        stats["augmenting_paths"] = paths
    return flow


def dinic(f: FlowNetwork, s: int, t: int, stats: Optional[dict] = None) -> int:
    """Level graph + blocking flow with an iterative DFS. O(V^2 E). Does not modify f."""
    cap, to, out = list(f.cap), f.to, f.out
    flow = phases = 0
    while True:
        level = [-1] * f.n
        level[s] = 0
        queue = [s]
        head = 0
        while head < len(queue):
            u = queue[head]
            head += 1
            for e in out[u]:
                v = to[e]
                if level[v] < 0 and cap[e] > 0:
                    level[v] = level[u] + 1
                    queue.append(v)
        if level[t] < 0:
            break
        phases += 1
        it = [0] * f.n
        while True:
            stack, arcs = [s], []
            while stack and stack[-1] != t:
                u = stack[-1]
                lst = out[u]
                i = it[u]
                while i < len(lst):
                    e = lst[i]
                    if cap[e] > 0 and level[to[e]] == level[u] + 1:
                        break
                    i += 1
                it[u] = i
                if i < len(lst):
                    stack.append(to[lst[i]])
                    arcs.append(lst[i])
                else:  # dead end
                    stack.pop()
                    if arcs:
                        arcs.pop()
                        it[stack[-1]] += 1
            if not stack:
                break
            push = min(cap[e] for e in arcs)
            for e in arcs:
                cap[e] -= push
                cap[e ^ 1] += push
            flow += push
    if stats is not None:
        stats["phases"] = phases
    return flow
