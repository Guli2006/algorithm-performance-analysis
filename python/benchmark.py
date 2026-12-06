"""Benchmark the pure-Python implementations and write a CSV in the same
format as the C++ benchmark:

    category,algorithm,input,n,time_ns

Usage:
    python python/benchmark.py                 # full run -> results/python_benchmark.csv
    python python/benchmark.py --quick         # tiny sizes (CI smoke test)
    python python/benchmark.py --section shortest_path --section max_flow --append
                                               # only some sections, appended to the CSV

Sections: sorting, searching, graph, shortest_path, max_flow.
"""
from __future__ import annotations

import argparse
import csv
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from algorithms.graph_traversal import bfs, connected_components, dfs, random_graph  # noqa: E402
from algorithms.paths_flows import (  # noqa: E402
    bellman_ford, bellman_ford_worst_case, bipartite_matching_network, dense_weighted_graph,
    dijkstra_array, dijkstra_heap, dinic, edmonds_karp, random_weighted_graph)
from algorithms.searching import ALL_SEARCHES  # noqa: E402
from algorithms.sorting import ALL_SORTS  # noqa: E402

QUADRATIC = {"insertion_sort", "selection_sort"}


def make_input(kind: str, n: int, rng: random.Random) -> list[int]:
    if kind == "few_unique":
        return [rng.randrange(10) for _ in range(n)]
    a = [rng.randint(-10**9, 10**9) for _ in range(n)]
    if kind == "sorted":
        a.sort()
    elif kind == "reversed":
        a.sort(reverse=True)
    elif kind == "nearly_sorted":
        a.sort()
        for _ in range(n // 100 + 1):
            i, j = rng.randrange(n), rng.randrange(n)
            a[i], a[j] = a[j], a[i]
    return a


def measure(fn, reps: int) -> float:
    samples = []
    for _ in range(reps):
        t0 = time.perf_counter_ns()
        fn()
        samples.append(time.perf_counter_ns() - t0)
    return statistics.median(samples)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "results" / "python_benchmark.csv"))
    ap.add_argument("--section", action="append", default=[])
    ap.add_argument("--append", action="store_true",
                    help="replace only the rows of the selected sections in an existing CSV")
    ap.add_argument("--counters", default=None, help="CSV file for operation counts")
    args = ap.parse_args()
    want = (lambda name: not args.section or name in args.section)
    counters = []

    reps = 3
    rng = random.Random(42)
    quad_cap = 512 if args.quick else 4096
    fast_cap = 4096 if args.quick else 262144
    rows = []

    for kind in ["random", "sorted", "reversed", "nearly_sorted", "few_unique"] if want("sorting") else []:
        n = 256
        while n <= fast_cap:
            for name, fn in ALL_SORTS.items():
                if name in QUADRATIC and n > quad_cap:
                    continue
                if name == "counting_sort" and kind != "few_unique":
                    continue  # value range of 2e9 makes counting sort impractical
                data = make_input(kind, n, rng)
                result = fn(data)
                assert result == sorted(data), f"{name} failed on {kind}"
                rows.append(("sorting", name, kind, n, measure(lambda: fn(data), reps)))
            n *= 2

    n = 1024
    search_cap = 16384 if args.quick else 1_048_576
    while want("searching") and n <= search_cap:
        a = list(range(0, 2 * n, 2))
        queries = [rng.randrange(2 * n + 1) for _ in range(500)]
        for name, fn in ALL_SEARCHES.items():
            if name == "linear_search" and n > 65536:
                continue
            total = measure(lambda: [fn(a, q) for q in queries], reps)
            rows.append(("searching", name, "uniform", n, total / len(queries)))
        n *= 4

    n = 1024
    graph_cap = 8192 if args.quick else 262144
    while want("graph") and n <= graph_cap:
        g = random_graph(n, 4 * n, seed=n)
        size = n + 4 * n
        rows.append(("graph", "bfs", "random_sparse", size, measure(lambda: bfs(g, 0), reps)))
        rows.append(("graph", "dfs_iterative", "random_sparse", size, measure(lambda: dfs(g, 0), reps)))
        rows.append(("graph", "connected_components", "random_sparse", size,
                     measure(lambda: connected_components(g), reps)))
        n *= 2

    # ---- weighted shortest paths ("n" = V + E)
    def run_sp(adj, inp, with_array):
        size = len(adj) + sum(len(a) for a in adj)
        rows.append(("shortest_path", "dijkstra_heap", inp, size, measure(lambda: dijkstra_heap(adj, 0), reps)))
        if with_array:
            rows.append(("shortest_path", "dijkstra_array", inp, size,
                         measure(lambda: dijkstra_array(adj, 0), reps)))
        st = {}
        rows.append(("shortest_path", "bellman_ford", inp, size, measure(lambda: bellman_ford(adj, 0, st), reps)))
        counters.append(("bellman_ford", inp, len(adj), size, "rounds", st["rounds"]))

    if want("shortest_path"):
        n = 1024
        while n <= (8192 if args.quick else 131072):
            run_sp(random_weighted_graph(n, 4 * n, seed=n), "random_sparse", n <= (2048 if args.quick else 4096))
            n *= 2
        n = 128
        while n <= (256 if args.quick else 1024):
            run_sp(dense_weighted_graph(n, 0.5, seed=n), "dense", True)
            n *= 2
        n = 256
        while n <= (512 if args.quick else 2048):
            run_sp(bellman_ford_worst_case(n, seed=n), "worst_case_chain", False)
            n *= 2

    # ---- maximum flow on bipartite matching networks
    if want("max_flow"):
        L = 512
        while L <= (2048 if args.quick else 32768):
            f = bipartite_matching_network(L, 3, seed=L)
            size = f.n + f.arc_count()
            sd, se = {}, {}
            rows.append(("max_flow", "dinic", "bipartite_matching", size,
                         measure(lambda: dinic(f, 0, 2 * L + 1, sd), reps)))
            counters.append(("dinic", "bipartite_matching", f.n, size, "phases", sd["phases"]))
            if L <= (1024 if args.quick else 4096):
                rows.append(("max_flow", "edmonds_karp", "bipartite_matching", size,
                             measure(lambda: edmonds_karp(f, 0, 2 * L + 1, se), reps)))
                counters.append(("edmonds_karp", "bipartite_matching", f.n, size, "augmenting_paths",
                                 se["augmenting_paths"]))
            L *= 2

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    header = ["category", "algorithm", "input", "n", "time_ns"]
    kept = []
    if args.append and out.exists():
        sections = set(args.section)
        with out.open() as f:
            kept = [r for r in csv.reader(f)][1:]
        kept = [r for r in kept if r[0] not in sections]
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(kept)
        for cat, alg, inp, n, t in rows:
            w.writerow([cat, alg, inp, n, int(t)])
    print(f"wrote {len(rows)} new rows to {out}")
    if args.counters:
        with open(args.counters, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["algorithm", "input", "vertices", "n", "counter", "value"])
            w.writerows(counters)


if __name__ == "__main__":
    main()
