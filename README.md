# Algorithmic Performance & Time Complexity Analysis

![CI](https://github.com/Guli2006/algorithm-performance-analysis/actions/workflows/ci.yml/badge.svg)
![C++17](https://img.shields.io/badge/C%2B%2B-17-blue) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

Does the measured runtime of classical algorithms actually follow their textbook
Big-O class? This project implements sorting, searching and graph-traversal
algorithms in **C++** and **Python**, benchmarks them on inputs of growing size
and different distributions, and then **fits complexity models to the
measurements** to check theory against practice.

*Started as coursework for Algorithm Design & Analysis (Dokuz Eylül University).*

## What is inside

| Category | Algorithms | Inputs |
|---|---|---|
| Sorting | insertion, selection, merge, quick, heap, counting, radix (LSD, base 256), `std::sort` / Timsort | random, sorted, reversed, nearly sorted, few unique values |
| Searching | linear, binary, interpolation, exponential | uniformly spaced sorted array |
| Graphs | BFS, iterative DFS, connected components, topological sort (Kahn) | sparse random graphs G(n, m = 4n) |

```
cpp/include/        header-only C++17 implementations (sorting, searching, graph)
cpp/src/            benchmark driver -> CSV
cpp/tests/          C++ correctness tests (vs std::sort, cross-checks)
python/algorithms/  the same algorithms in pure Python
python/benchmark.py Python benchmark driver -> CSV
analysis/analyze.py model fitting + plots
results/            raw measurements and fitted-model table
plots/              figures used below
```

## Method

* Every point is the **median of 5 runs** (3 for Python); the median is robust to OS noise.
* Fixed random seeds, so all inputs are reproducible.
* Each sort is verified (`is_sorted`) after every timed run, so a fast but wrong result can never be reported.
* For each series we compute the **log–log slope** (an O(nᵏ) algorithm tends to slope k) and fit
  `t = c · f(n)` for f ∈ {n, n log n, n²} (or {1, log log n, log n, n} for searching),
  choosing the model with the smallest RMS **relative** error. The optimal c for a fixed f has a closed form, so no iterative fitting is needed.

## Results

**61 of 80** measured series match their textbook class exactly, **12** are
statistically indistinguishable from it (n vs n log n over this range), and
**7** deviate. The deviations are the most interesting part; see below.
Full table: [`results/complexity_fit.md`](results/complexity_fit.md).

### Sorting

![Sorting by input](plots/sorting_by_input.png)

* Quadratic algorithms show slope ≈ 1.9–2.0 on random input, as expected. At n = 32 768, insertion sort takes 83 ms and selection sort 180 ms, while `std::sort` needs 1.5 ms.
* **Insertion sort is input-sensitive, selection sort is not.** On sorted input insertion sort is linear. On "nearly sorted" input (1 % of positions randomly swapped) it is still **quadratic**, only ~30× faster than on random data. That matches the theory: its cost is Θ(n + I), where I is the number of inversions, and each random long-distance swap creates Θ(n) inversions, so I = Θ(n²/100).
* The C++ merge sort skips merging when `a[mid-1] <= a[mid]`, which makes it **O(n) on sorted input**. The fit detects this.
* Radix sort is the fastest on large random inputs (22 ms vs 128 ms for `std::sort` at n ≈ 2.1 M): O(n) with four passes over the data.

![Normalised](plots/sorting_normalised.png)

Dividing time by n·log₂n should give a flat line for Θ(n log n) algorithms. It is roughly flat but drifts upward once the data no longer fits in cache.

### Searching

![Searching](plots/searching.png)

At n = 16.7 M elements a binary search takes ~0.5 µs per query, while interpolation search on uniformly spaced data needs ~10 ns (log log n ≈ 4.6 probes). Linear search at only 1 M elements already costs ~216 µs per query.

### Graph traversal: where theory and hardware disagree

![Graph traversal](plots/graph_traversal.png)

BFS/DFS are Θ(V + E), so the time per vertex+edge should be constant. It isn't:
it grows ~5–6× from small to large graphs (fitted slope 1.2–1.3 instead of 1.0).
The algorithm does the same number of operations per edge; what changes is **the
cost of each operation**. In a random graph, neighbours are scattered across memory.
Once the adjacency lists outgrow the CPU caches (here 4 MiB L2), almost every
neighbour access becomes a cache miss. The RAM model behind Big-O assumes every memory access costs the same, and this experiment shows where that assumption breaks.

### C++ vs Python

![C++ vs Python](plots/cpp_vs_python.png)

Same algorithms, same asymptotics, very different constants: pure-Python loops are **12–150×** slower. Python `heap_sort` is "only" 2–8× slower because `heapq` is implemented in C.

### A bug the benchmark found

The first Python quicksort used a **median-of-three pivot with a 3-way partition**.
Its tests all passed, but the benchmark showed it taking **9.8 s** on 262 144
already-sorted elements (slope ≈ 1.6). The 3-way partition moves elements
greater than the pivot to the end of the range in reverse order, which creates
exactly the kind of pattern median-of-three handles badly. Switching to a
**uniformly random pivot** brought it to **0.6 s**, and it is now Θ(n log n)
in expectation for every input. Correctness tests alone would not have caught this.

## Reproduce

```bash
# C++ (Release build, -Wall -Wextra -Wpedantic)
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
ctest --test-dir build                      # correctness tests
./build/benchmark > results/cpp_benchmark.csv   # ~1 min

# Python
pip install -r requirements.txt
pytest -q
python python/benchmark.py                  # a few minutes

# Analysis + figures
python analysis/analyze.py
```

Measurements in `results/` were taken on a 2-core Intel Xeon (4 MiB L2), g++ 13.3 `-O3`, Python 3.13.
Absolute times will differ on other machines; slopes and fitted classes should not.

## Possible extensions

* Count cache misses directly with `perf stat` to confirm the graph-traversal explanation.
* Relabel vertices in BFS order (better locality) and measure the speed-up.
* Add adversarial "median-of-three killer" inputs for the C++ quicksort.

## License

MIT © 2026 Guli Jumaniyazova
