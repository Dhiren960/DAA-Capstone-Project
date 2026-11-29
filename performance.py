import os
import time
from data_gen import generate_graph, generate_parcels
from sorting import merge_sort, insertion_sort, quick_sort
from knapsack import knapsack_dp
from graph import nearest_neighbor_route

SIZES = [10, 50, 100, 200, 500, 1000]


def timed(fn, *args):
    start = time.perf_counter()
    result = fn(*args)
    return result, (time.perf_counter() - start) * 1000


rows = []
for n in SIZES:
    nodes = max(10, n // 5)
    graph, names = generate_graph(nodes)
    parcels = generate_parcels(n, names)
    capacity = min(200, sum(p["weight"] for p in parcels) // 3)

    merged, t_merge = timed(merge_sort, parcels)
    _, t_insert = timed(insertion_sort, parcels)
    _, t_quick = timed(quick_sort, parcels)
    (best, chosen, _), t_knap = timed(knapsack_dp, merged, capacity)
    stops = sorted({p["destination"] for p in chosen})
    (order, total, _), t_route = timed(nearest_neighbor_route, graph, "Depot", stops)

    rows.append((n, t_merge, t_insert, t_quick, t_knap, t_route))

print("Runtime in milliseconds")
print(f"{'Parcels':>8}{'Merge':>10}{'Insertion':>11}{'Quick':>10}{'Knapsack':>11}{'Route':>10}")
for r in rows:
    print(f"{r[0]:>8}{r[1]:>10.3f}{r[2]:>11.3f}{r[3]:>10.3f}{r[4]:>11.3f}{r[5]:>10.3f}")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

os.makedirs("charts", exist_ok=True)
ns = [r[0] for r in rows]

plt.figure(figsize=(7, 4.5))
plt.plot(ns, [r[1] for r in rows], "o-", label="Merge Sort")
plt.plot(ns, [r[2] for r in rows], "s-", label="Insertion Sort")
plt.plot(ns, [r[3] for r in rows], "^-", label="Quick Sort")
plt.xlabel("Number of parcels")
plt.ylabel("Runtime (ms)")
plt.title("Sorting runtime")
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig("charts/sorting_runtime.png", dpi=150)
plt.close()

plt.figure(figsize=(7, 4.5))
plt.plot(ns, [r[1] for r in rows], "o-", label="Sorting")
plt.plot(ns, [r[4] for r in rows], "s-", label="Knapsack")
plt.plot(ns, [r[5] for r in rows], "^-", label="Route")
plt.xlabel("Number of parcels")
plt.ylabel("Runtime (ms)")
plt.title("Runtime of major steps")
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig("charts/pipeline_runtime.png", dpi=150)
plt.close()

print("\nCharts saved in the charts folder")