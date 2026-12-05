"""Benchmark the pure-Python implementations and write a CSV in the same
format as the C++ benchmark:

    category,algorithm,input,n,time_ns

Usage:
    python python/benchmark.py                 # full run -> results/python_benchmark.csv
    python python/benchmark.py --quick         # tiny sizes (CI smoke test)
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
    args = ap.parse_args()

    reps = 3
    rng = random.Random(42)
    quad_cap = 512 if args.quick else 4096
    fast_cap = 4096 if args.quick else 262144
    rows = []

    for kind in ["random", "sorted", "reversed", "nearly_sorted", "few_unique"]:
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
    while n <= search_cap:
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
    while n <= graph_cap:
        g = random_graph(n, 4 * n, seed=n)
        size = n + 4 * n
        rows.append(("graph", "bfs", "random_sparse", size, measure(lambda: bfs(g, 0), reps)))
        rows.append(("graph", "dfs_iterative", "random_sparse", size, measure(lambda: dfs(g, 0), reps)))
        rows.append(("graph", "connected_components", "random_sparse", size,
                     measure(lambda: connected_components(g), reps)))
        n *= 2

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category", "algorithm", "input", "n", "time_ns"])
        for cat, alg, inp, n, t in rows:
            w.writerow([cat, alg, inp, n, int(t)])
    print(f"wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
