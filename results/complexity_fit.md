| language   | category      | algorithm            | input              | n_range           |   slope | expected   | best_fit   | verdict             |
|:-----------|:--------------|:---------------------|:-------------------|:------------------|--------:|:-----------|:-----------|:--------------------|
| C++        | graph         | bfs                  | random_sparse      | 20,480–5,242,880  |    1.25 | n          | n log n    | ⚠️ deviates         |
| C++        | graph         | connected_components | random_sparse      | 20,480–5,242,880  |    1.22 | n          | n log n    | ⚠️ deviates         |
| C++        | graph         | dfs_iterative        | random_sparse      | 20,480–5,242,880  |    1.3  | n          | n log n    | ⚠️ deviates         |
| C++        | max_flow      | dinic                | bipartite_matching | 28,674–917,506    |    1.56 | n^1.5      | n^1.5      | ✅ match             |
| C++        | max_flow      | edmonds_karp         | bipartite_matching | 28,674–114,690    |    2.73 | n^2        | n^2        | ✅ match             |
| C++        | searching     | binary_search        | uniform            | 4,096–16,777,216  |    0.27 | log n      | log n      | ✅ match             |
| C++        | searching     | exponential_search   | uniform            | 4,096–16,777,216  |    0.28 | log n      | log n      | ✅ match             |
| C++        | searching     | interpolation_search | uniform            | 4,096–16,777,216  |    0.03 | log log n  | log log n  | ✅ match             |
| C++        | searching     | linear_search        | uniform            | 4,096–1,048,576   |    1.01 | n          | n          | ✅ match             |
| C++        | shortest_path | bellman_ford         | dense              | 130,937–8,390,656 |    1.32 | n log n    | n^1.5      | ⚠️ deviates         |
| C++        | shortest_path | bellman_ford         | random_sparse      | 20,480–5,242,880  |    1.39 | n log n    | n^1.5      | ⚠️ deviates         |
| C++        | shortest_path | bellman_ford         | worst_case_chain   | 5,117–40,954      |    2.44 | n^2        | n^2        | ✅ match             |
| C++        | shortest_path | dijkstra_array       | dense              | 130,937–8,390,656 |    1.04 | n          | n log n    | ≈ indistinguishable |
| C++        | shortest_path | dijkstra_array       | random_sparse      | 20,480–81,920     |    2.42 | n^2        | n^2        | ✅ match             |
| C++        | shortest_path | dijkstra_heap        | dense              | 130,937–8,390,656 |    0.97 | n log n    | n          | ≈ indistinguishable |
| C++        | shortest_path | dijkstra_heap        | random_sparse      | 20,480–5,242,880  |    1.35 | n log n    | n^1.5      | ⚠️ deviates         |
| C++        | shortest_path | dijkstra_heap        | worst_case_chain   | 5,117–40,954      |    1.01 | n log n    | n          | ≈ indistinguishable |
| C++        | sorting       | heap_sort            | few_unique         | 1,024–2,097,152   |    1.02 | n log n    | n          | ≈ indistinguishable |
| C++        | sorting       | heap_sort            | nearly_sorted      | 1,024–2,097,152   |    1.03 | n log n    | n          | ≈ indistinguishable |
| C++        | sorting       | heap_sort            | random             | 1,024–2,097,152   |    1.12 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | heap_sort            | reversed           | 1,024–2,097,152   |    1.05 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | heap_sort            | sorted             | 1,024–2,097,152   |    1.03 | n log n    | n          | ≈ indistinguishable |
| C++        | sorting       | insertion_sort       | few_unique         | 1,024–32,768      |    1.95 | n^2        | n^2        | ✅ match             |
| C++        | sorting       | insertion_sort       | nearly_sorted      | 1,024–32,768      |    1.89 | n^2        | n^2        | ✅ match             |
| C++        | sorting       | insertion_sort       | random             | 1,024–32,768      |    1.93 | n^2        | n^2        | ✅ match             |
| C++        | sorting       | insertion_sort       | reversed           | 1,024–32,768      |    1.98 | n^2        | n^2        | ✅ match             |
| C++        | sorting       | insertion_sort       | sorted             | 1,024–32,768      |    1.2  | n          | n log n    | ⚠️ deviates         |
| C++        | sorting       | merge_sort           | few_unique         | 1,024–2,097,152   |    1.03 | n log n    | n          | ≈ indistinguishable |
| C++        | sorting       | merge_sort           | nearly_sorted      | 1,024–2,097,152   |    1.08 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | merge_sort           | random             | 1,024–2,097,152   |    1.08 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | merge_sort           | reversed           | 1,024–2,097,152   |    1.06 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | merge_sort           | sorted             | 1,024–2,097,152   |    1.04 | n          | n          | ✅ match             |
| C++        | sorting       | quick_sort           | few_unique         | 1,024–2,097,152   |    1.01 | n log n    | n          | ≈ indistinguishable |
| C++        | sorting       | quick_sort           | nearly_sorted      | 1,024–2,097,152   |    1.09 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | quick_sort           | random             | 1,024–2,097,152   |    1.09 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | quick_sort           | reversed           | 1,024–2,097,152   |    1.1  | n log n    | n log n    | ✅ match             |
| C++        | sorting       | quick_sort           | sorted             | 1,024–2,097,152   |    1.09 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | radix_sort           | few_unique         | 1,024–2,097,152   |    1.01 | n          | n          | ✅ match             |
| C++        | sorting       | radix_sort           | nearly_sorted      | 1,024–2,097,152   |    1.08 | n          | n log n    | ≈ indistinguishable |
| C++        | sorting       | radix_sort           | random             | 1,024–2,097,152   |    1.05 | n          | n log n    | ≈ indistinguishable |
| C++        | sorting       | radix_sort           | reversed           | 1,024–2,097,152   |    1.07 | n          | n log n    | ≈ indistinguishable |
| C++        | sorting       | radix_sort           | sorted             | 1,024–2,097,152   |    1.07 | n          | n log n    | ≈ indistinguishable |
| C++        | sorting       | selection_sort       | few_unique         | 1,024–32,768      |    1.97 | n^2        | n^2        | ✅ match             |
| C++        | sorting       | selection_sort       | nearly_sorted      | 1,024–32,768      |    1.99 | n^2        | n^2        | ✅ match             |
| C++        | sorting       | selection_sort       | random             | 1,024–32,768      |    1.9  | n^2        | n^2        | ✅ match             |
| C++        | sorting       | selection_sort       | reversed           | 1,024–32,768      |    1.98 | n^2        | n^2        | ✅ match             |
| C++        | sorting       | selection_sort       | sorted             | 1,024–32,768      |    1.99 | n^2        | n^2        | ✅ match             |
| C++        | sorting       | std_sort             | few_unique         | 1,024–2,097,152   |    1.01 | n log n    | n          | ≈ indistinguishable |
| C++        | sorting       | std_sort             | nearly_sorted      | 1,024–2,097,152   |    1.07 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | std_sort             | random             | 1,024–2,097,152   |    1.09 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | std_sort             | reversed           | 1,024–2,097,152   |    1.07 | n log n    | n log n    | ✅ match             |
| C++        | sorting       | std_sort             | sorted             | 1,024–2,097,152   |    1.06 | n log n    | n log n    | ✅ match             |
| Python     | graph         | bfs                  | random_sparse      | 20,480–1,310,720  |    1.41 | n          | n log n    | ⚠️ deviates         |
| Python     | graph         | connected_components | random_sparse      | 20,480–1,310,720  |    1.46 | n          | n log n    | ⚠️ deviates         |
| Python     | graph         | dfs_iterative        | random_sparse      | 20,480–1,310,720  |    1.35 | n          | n log n    | ⚠️ deviates         |
| Python     | max_flow      | dinic                | bipartite_matching | 28,674–229,378    |    1.88 | n^1.5      | n^2        | ⚠️ deviates         |
| Python     | max_flow      | edmonds_karp         | bipartite_matching | 3,586–28,674      |    2.09 | n^2        | n^2        | ✅ match             |
| Python     | searching     | binary_search        | uniform            | 4,096–1,048,576   |    0.16 | log n      | log n      | ✅ match             |
| Python     | searching     | exponential_search   | uniform            | 4,096–1,048,576   |    0.14 | log n      | log n      | ✅ match             |
| Python     | searching     | interpolation_search | uniform            | 4,096–1,048,576   |    0.01 | log log n  | 1          | ≈ indistinguishable |
| Python     | searching     | linear_search        | uniform            | 1,024–65,536      |    1.04 | n          | n          | ✅ match             |
| Python     | shortest_path | bellman_ford         | dense              | 8,203–524,268     |    1.05 | n log n    | n          | ≈ indistinguishable |
| Python     | shortest_path | bellman_ford         | random_sparse      | 20,480–655,360    |    1.65 | n log n    | n^1.5      | ⚠️ deviates         |
| Python     | shortest_path | bellman_ford         | worst_case_chain   | 1,275–10,238      |    2.16 | n^2        | n^2        | ✅ match             |
| Python     | shortest_path | dijkstra_array       | dense              | 8,203–524,268     |    1.02 | n          | n          | ✅ match             |
| Python     | shortest_path | dijkstra_array       | random_sparse      | 5,120–20,480      |    1.78 | n^2        | n^2        | ✅ match             |
| Python     | shortest_path | dijkstra_heap        | dense              | 8,203–524,268     |    0.93 | n log n    | n          | ≈ indistinguishable |
| Python     | shortest_path | dijkstra_heap        | random_sparse      | 20,480–655,360    |    1.53 | n log n    | n^1.5      | ⚠️ deviates         |
| Python     | shortest_path | dijkstra_heap        | worst_case_chain   | 1,275–10,238      |    1.15 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | builtin_sorted       | few_unique         | 1,024–262,144     |    1.05 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | builtin_sorted       | nearly_sorted      | 1,024–262,144     |    1.28 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | builtin_sorted       | random             | 1,024–262,144     |    1.17 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | builtin_sorted       | reversed           | 1,024–262,144     |    1.26 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | builtin_sorted       | sorted             | 1,024–262,144     |    1.31 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | counting_sort        | few_unique         | 1,024–262,144     |    1.02 | n          | n          | ✅ match             |
| Python     | sorting       | heap_sort            | few_unique         | 1,024–262,144     |    1.06 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | heap_sort            | nearly_sorted      | 1,024–262,144     |    1.21 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | heap_sort            | random             | 1,024–262,144     |    1.32 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | heap_sort            | reversed           | 1,024–262,144     |    1.16 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | heap_sort            | sorted             | 1,024–262,144     |    1.23 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | insertion_sort       | few_unique         | 1,024–4,096       |    2.08 | n^2        | n^2        | ✅ match             |
| Python     | sorting       | insertion_sort       | nearly_sorted      | 1,024–4,096       |    1.75 | n^2        | n^2        | ✅ match             |
| Python     | sorting       | insertion_sort       | random             | 1,024–4,096       |    2.02 | n^2        | n^2        | ✅ match             |
| Python     | sorting       | insertion_sort       | reversed           | 1,024–4,096       |    2.05 | n^2        | n^2        | ✅ match             |
| Python     | sorting       | insertion_sort       | sorted             | 1,024–4,096       |    1.01 | n          | n          | ✅ match             |
| Python     | sorting       | merge_sort           | few_unique         | 1,024–262,144     |    1.1  | n log n    | n log n    | ✅ match             |
| Python     | sorting       | merge_sort           | nearly_sorted      | 1,024–262,144     |    1.17 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | merge_sort           | random             | 1,024–262,144     |    1.15 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | merge_sort           | reversed           | 1,024–262,144     |    1.22 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | merge_sort           | sorted             | 1,024–262,144     |    1.17 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | quick_sort           | few_unique         | 1,024–262,144     |    1    | n log n    | n          | ≈ indistinguishable |
| Python     | sorting       | quick_sort           | nearly_sorted      | 1,024–262,144     |    1.14 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | quick_sort           | random             | 1,024–262,144     |    1.13 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | quick_sort           | reversed           | 1,024–262,144     |    1.13 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | quick_sort           | sorted             | 1,024–262,144     |    1.13 | n log n    | n log n    | ✅ match             |
| Python     | sorting       | selection_sort       | few_unique         | 1,024–4,096       |    2.01 | n^2        | n^2        | ✅ match             |
| Python     | sorting       | selection_sort       | nearly_sorted      | 1,024–4,096       |    2    | n^2        | n^2        | ✅ match             |
| Python     | sorting       | selection_sort       | random             | 1,024–4,096       |    2    | n^2        | n^2        | ✅ match             |
| Python     | sorting       | selection_sort       | reversed           | 1,024–4,096       |    2.01 | n^2        | n^2        | ✅ match             |
| Python     | sorting       | selection_sort       | sorted             | 1,024–4,096       |    1.97 | n^2        | n^2        | ✅ match             |