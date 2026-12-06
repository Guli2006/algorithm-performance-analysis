"""Compare theoretical complexity with measured runtime.

For every (language, algorithm, input) series we:

1. Estimate the empirical growth exponent ``k`` by a least-squares fit of
   log(time) = k * log(n) + c. For an O(n^k) algorithm the slope tends to k
   (O(n log n) shows up as a slope slightly above 1).
2. Fit three candidate models  t = c * f(n)  with f in {n, n log n, n^2}
   (and {1, log n} for searching) and pick the one with the smallest
   relative error. This is how we check whether the measured behaviour matches
   the textbook complexity class.

Outputs:
    results/complexity_fit.csv   - one row per series
    results/complexity_fit.md    - the same as a Markdown table (used in README)
    plots/*.png                  - figures
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
PLOTS = ROOT / "plots"

EXPECTED = {
    # (algorithm, input) -> expected class; "*" matches any input
    ("insertion_sort", "sorted"): "n",
    # Insertion sort is O(n + I), I = number of inversions. Swapping n/100
    # random pairs creates Θ(n) inversions PER swap, so I = Θ(n²/100):
    # still quadratic, just with a ~100x smaller constant.
    ("insertion_sort", "*"): "n^2",
    ("selection_sort", "*"): "n^2",
    ("merge_sort", "*"): "n log n",
    ("quick_sort", "*"): "n log n",
    ("heap_sort", "*"): "n log n",
    ("std_sort", "*"): "n log n",
    ("builtin_sorted", "*"): "n log n",
    ("radix_sort", "*"): "n",
    ("counting_sort", "*"): "n",
    ("linear_search", "*"): "n",
    ("binary_search", "*"): "log n",
    ("exponential_search", "*"): "log n",
    ("interpolation_search", "*"): "log log n",
    ("bfs", "*"): "n",
    ("dfs_iterative", "*"): "n",
    ("connected_components", "*"): "n",
    # Weighted shortest paths; n = V + E.
    ("dijkstra_heap", "*"): "n log n",            # O((V + E) log V)
    ("dijkstra_array", "random_sparse"): "n^2",   # O(V^2) and V = n / 5
    ("dijkstra_array", "dense"): "n",             # O(V^2) = O(E) when E ~ V^2 / 2
    # Bellman–Ford is O(V E) in the worst case, but it stops after the first
    # pass without a relaxation: (#passes - 1) = the largest number of edges
    # on a shortest path, which is O(log V) on random graphs -> O(E log V).
    ("bellman_ford", "random_sparse"): "n log n",
    ("bellman_ford", "dense"): "n log n",
    ("bellman_ford", "worst_case_chain"): "n^2",  # V - 1 passes over E ~ 4V edges
    # Max flow on unit-capacity bipartite networks (maximum matching).
    ("dinic", "*"): "n^1.5",                      # O(E sqrt V) (Hopcroft–Karp bound)
    ("edmonds_karp", "*"): "n^2",                 # ~V/2 augmenting paths x O(E) BFS
}

MODELS = {
    "1": lambda n: np.ones_like(n),
    "log log n": lambda n: np.log2(np.log2(n)),
    "log n": lambda n: np.log2(n),
    "n": lambda n: n,
    "n log n": lambda n: n * np.log2(n),
    "n^1.5": lambda n: n**1.5,
    "n^2": lambda n: n**2,
}

CANDIDATES = {
    "searching": ["1", "log log n", "log n", "n"],
    "shortest_path": ["n", "n log n", "n^1.5", "n^2"],
    "max_flow": ["n", "n log n", "n^1.5", "n^2"],
}
DEFAULT_CANDIDATES = ["n", "n log n", "n^2"]


# Language-specific overrides.
EXPECTED_CPP = {
    # The C++ merge sort skips the merge when a[mid-1] <= a[mid],
    # which makes it O(n) on already-sorted input.
    ("merge_sort", "sorted"): "n",
}


def expected_class(alg: str, inp: str, lang: str = "") -> str:
    if lang == "C++" and (alg, inp) in EXPECTED_CPP:
        return EXPECTED_CPP[(alg, inp)]
    return EXPECTED.get((alg, inp), EXPECTED.get((alg, "*"), "?"))


def model_errors(n: np.ndarray, t: np.ndarray, candidates: list[str]) -> dict[str, float]:
    """RMS relative error of the best fit t ~ c * f(n) for each candidate f.

    For fixed f the optimal c (in relative-error sense) has a closed form:
    minimise sum((c f_i - t_i)/t_i)^2  ->  c = sum(f_i/t_i) / sum((f_i/t_i)^2).
    """
    errs = {}
    for name in candidates:
        r = MODELS[name](n) / t
        c = r.sum() / (r**2).sum()
        errs[name] = float(np.sqrt(np.mean((c * r - 1) ** 2)))
    return errs


def verdict(errs: dict[str, float], expected: str, slope: float) -> tuple[str, str]:
    best = min(errs, key=errs.get)
    if best == expected:
        return best, "✅ match"
    # n and n·log n differ only by a factor log n, which grows very slowly:
    # over 2^10..2^21 both give a log-log slope close to 1.
    near_linear = {best, expected} <= {"n", "n log n"} and abs(slope - 1) < 0.15
    # log log n is almost constant over any realistic range.
    near_const = {best, expected} <= {"1", "log log n"}
    if near_linear or near_const:
        return best, "≈ indistinguishable"
    return best, "⚠️ deviates"


def load() -> pd.DataFrame:
    frames = []
    for lang, fname in [("C++", "cpp_benchmark.csv"), ("Python", "python_benchmark.csv")]:
        p = RESULTS / fname
        if p.exists():
            df = pd.read_csv(p)
            df["language"] = lang
            frames.append(df)
    if not frames:
        raise SystemExit("No benchmark CSVs found in results/. Run the benchmarks first.")
    return pd.concat(frames, ignore_index=True)


def fit_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (lang, cat, alg, inp), g in df.groupby(["language", "category", "algorithm", "input"]):
        g = g.sort_values("n")
        # Ignore the smallest sizes where constant overheads / caches dominate.
        g = g[g["n"] >= g["n"].min() * 4] if len(g) >= 5 else g
        if len(g) < 3:
            continue
        n = g["n"].to_numpy(dtype=float)
        t = g["time_ns"].to_numpy(dtype=float).clip(min=1)
        slope = np.polyfit(np.log(n), np.log(t), 1)[0]
        cands = CANDIDATES.get(cat, DEFAULT_CANDIDATES)
        exp = expected_class(alg, inp, lang)
        best, status = verdict(model_errors(n, t, cands), exp, slope)
        rows.append({
            "language": lang, "category": cat, "algorithm": alg, "input": inp,
            "n_range": f"{int(n.min()):,}–{int(n.max()):,}",
            "slope": round(slope, 2), "expected": exp, "best_fit": best,
            "verdict": status,
        })
    return pd.DataFrame(rows)


def plot_sorting(df: pd.DataFrame) -> None:
    cpp = df[(df.language == "C++") & (df.category == "sorting")]
    inputs = ["random", "sorted", "reversed", "nearly_sorted", "few_unique"]
    fig, axes = plt.subplots(1, len(inputs), figsize=(22, 4.6), sharey=True)
    for ax, inp in zip(axes, inputs):
        sub = cpp[cpp.input == inp]
        for alg, g in sub.groupby("algorithm"):
            g = g.sort_values("n")
            ax.loglog(g.n, g.time_ns / 1e6, marker="o", ms=3, label=alg)
        ax.set_title(inp.replace("_", " "))
        ax.set_xlabel("n (elements)")
        ax.grid(True, which="both", alpha=0.3)
    axes[0].set_ylabel("time (ms, log scale)")
    axes[-1].legend(fontsize=8, loc="upper left")
    fig.suptitle("C++ sorting algorithms by input distribution (median of 5 runs)")
    fig.tight_layout()
    fig.savefig(PLOTS / "sorting_by_input.png", dpi=130)
    plt.close(fig)


def plot_normalised(df: pd.DataFrame) -> None:
    """time / (n log n): a flat line means the n log n model fits well."""
    cpp = df[(df.language == "C++") & (df.category == "sorting") & (df.input == "random")]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for alg in ["merge_sort", "quick_sort", "heap_sort", "std_sort", "radix_sort"]:
        g = cpp[cpp.algorithm == alg].sort_values("n")
        ax.semilogx(g.n, g.time_ns / (g.n * np.log2(g.n)), marker="o", ms=3, label=alg)
    ax.set_xlabel("n (elements)")
    ax.set_ylabel("time / (n · log₂ n)   [ns]")
    ax.set_title("Normalised cost on random input — flat = Θ(n log n)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOTS / "sorting_normalised.png", dpi=130)
    plt.close(fig)


def plot_searching(df: pd.DataFrame) -> None:
    cpp = df[(df.language == "C++") & (df.category == "searching")]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for alg, g in cpp.groupby("algorithm"):
        g = g.sort_values("n")
        ax.loglog(g.n, g.time_ns, marker="o", ms=4, label=alg)
    ax.set_xlabel("n (array size)")
    ax.set_ylabel("time per query (ns)")
    ax.set_title("C++ search: linear grows with n, the others barely move")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOTS / "searching.png", dpi=130)
    plt.close(fig)


def plot_graph(df: pd.DataFrame) -> None:
    """Cost per unit of input. Θ(V + E) predicts a flat line; in practice it
    rises once the graph no longer fits in the CPU caches (random neighbour
    accesses become main-memory accesses)."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
    for ax, lang in zip(axes, ["C++", "Python"]):
        sub = df[(df.language == lang) & (df.category == "graph")]
        for alg, g in sub.groupby("algorithm"):
            g = g.sort_values("n")
            ax.semilogx(g.n, g.time_ns / g.n, marker="o", ms=4, label=alg)
        ax.set_xlabel("V + E (log scale)")
        ax.set_ylabel("time per (V + E)   [ns]")
        ax.set_title(f"{lang}: traversal cost per vertex/edge")
        ax.set_ylim(bottom=0)
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    fig.suptitle("Θ(V + E) predicts a flat line — the rise is the memory hierarchy (cache misses)")
    fig.tight_layout()
    fig.savefig(PLOTS / "graph_traversal.png", dpi=130)
    plt.close(fig)


def plot_speedup(df: pd.DataFrame) -> None:
    sub = df[(df.category == "sorting") & (df.input == "random")]
    piv = sub.pivot_table(index=["algorithm", "n"], columns="language", values="time_ns").dropna()
    if piv.empty or "Python" not in piv:
        return
    piv["speedup"] = piv["Python"] / piv["C++"]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for alg in ["insertion_sort", "selection_sort", "merge_sort", "quick_sort", "heap_sort"]:
        if alg in piv.index.get_level_values(0):
            g = piv.loc[alg]
            ax.semilogx(g.index, g.speedup, marker="o", ms=3, label=alg)
    ax.set_xlabel("n (elements)")
    ax.set_ylabel("Python time / C++ time")
    ax.set_title("Same algorithm, different language: constant factors matter")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOTS / "cpp_vs_python.png", dpi=130)
    plt.close(fig)


def plot_shortest_paths(df: pd.DataFrame) -> None:
    sub = df[(df.language == "C++") & (df.category == "shortest_path")]
    if sub.empty:
        return
    inputs = [("random_sparse", "random sparse (E = 4V)"), ("dense", "dense (E ≈ V²/2)"),
              ("worst_case_chain", "Bellman–Ford worst case")]
    colors = {"dijkstra_heap": "#00798c", "dijkstra_array": "#edae49", "bellman_ford": "#d1495b"}
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.6), sharey=True)
    for ax, (inp, title) in zip(axes, inputs):
        for alg, g in sub[sub.input == inp].groupby("algorithm"):
            g = g.sort_values("n")
            ax.loglog(g.n, g.time_ns / 1e6, marker="o", ms=4, label=alg, color=colors.get(alg))
        ax.set_title(title)
        ax.set_xlabel("V + E")
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.grid(True, which="both", alpha=0.3)
        ax.legend(fontsize=8)
    axes[0].set_ylabel("time (ms, log scale)")
    fig.suptitle("C++ single-source shortest paths (median of 5 runs)")
    fig.tight_layout()
    fig.savefig(PLOTS / "shortest_paths.png", dpi=130)
    plt.close(fig)


def load_counters() -> pd.DataFrame:
    frames = []
    for lang, fname in [("C++", "cpp_counters.csv"), ("Python", "python_counters.csv")]:
        p = RESULTS / fname
        if p.exists():
            d = pd.read_csv(p)
            d["language"] = lang
            frames.append(d)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def plot_max_flow_and_counts(df: pd.DataFrame, cnt: pd.DataFrame) -> None:
    flow = df[df.category == "max_flow"]
    if flow.empty or cnt.empty:
        return
    fig, axes = plt.subplots(1, 3, figsize=(17, 4.6))
    ax = axes[0]
    for (lang, alg), g in flow.groupby(["language", "algorithm"]):
        g = g.sort_values("n")
        ax.loglog(g.n, g.time_ns / 1e6, marker="o" if lang == "C++" else "s", ms=4,
                  ls="-" if lang == "C++" else "--", label=f"{alg} ({lang})")
    ax.set_xlabel("V + E of the flow network")
    ax.set_ylabel("time (ms, log scale)")
    ax.set_title("Maximum bipartite matching as max flow")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)

    c = cnt[cnt.language == "C++"]
    ax = axes[1]
    for inp, g in c[(c.algorithm == "bellman_ford")].groupby("input"):
        g = g.sort_values("vertices")
        ax.loglog(g.vertices, g.value, marker="o", ms=4, label=f"Bellman–Ford, {inp.replace('_', ' ')}")
    v = np.array(sorted(c[c.algorithm == "bellman_ford"].vertices.unique()), dtype=float)
    ax.loglog(v, v - 1, "k:", lw=1, label="V − 1 (textbook bound)")
    ax.loglog(v, np.log2(v), "k--", lw=1, label="log₂ V")
    ax.set_xlabel("V")
    ax.set_ylabel("passes over the edge list")
    ax.set_title("Bellman–Ford: passes actually needed")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)

    ax = axes[2]
    d = c[c.algorithm == "dinic"].sort_values("vertices")
    e = c[c.algorithm == "edmonds_karp"].sort_values("vertices")
    ax.loglog(d.vertices, d.value, marker="o", ms=4, label="Dinic: phases")
    ax.loglog(d.vertices, 2 * np.sqrt(d.vertices), "k--", lw=1, label="2√V (bound on phases)")
    ax.loglog(e.vertices, e.value, marker="s", ms=4, label="Edmonds–Karp: augmenting paths")
    ax.set_xlabel("V")
    ax.set_ylabel("count")
    ax.set_title("Max flow: phases vs. augmenting paths")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(PLOTS / "max_flow_and_counts.png", dpi=130)
    plt.close(fig)


def main() -> None:
    PLOTS.mkdir(exist_ok=True)
    df = load()
    table = fit_table(df)
    table.to_csv(RESULTS / "complexity_fit.csv", index=False)
    (RESULTS / "complexity_fit.md").write_text(table.to_markdown(index=False))
    plot_sorting(df)
    plot_normalised(df)
    plot_searching(df)
    plot_graph(df)
    plot_speedup(df)
    plot_shortest_paths(df)
    plot_max_flow_and_counts(df, load_counters())
    print(table.verdict.value_counts().to_string())
    print(table[~table.verdict.str.startswith("✅")].to_string(index=False))


if __name__ == "__main__":
    main()
