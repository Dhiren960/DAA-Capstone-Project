import argparse
from data_gen import load_parcels_csv
from sorting import merge_sort
from knapsack import knapsack_dp, print_dp_table
from graph import Graph, nearest_neighbor_route

ap = argparse.ArgumentParser()
ap.add_argument("--parcels", default="data/parcels_small.csv")
ap.add_argument("--graph", default="data/graph_small.csv")
ap.add_argument("--capacity", type=int, default=15)
ap.add_argument("--depot", default="Depot")
args = ap.parse_args()

parcels = load_parcels_csv(args.parcels)
graph = Graph.from_csv(args.graph)

sorted_parcels = merge_sort(parcels)
print("Sorted parcels:", ", ".join(p["id"] for p in sorted_parcels))

best_value, selected, dp = knapsack_dp(sorted_parcels, args.capacity)
print("\nDP table:")
print_dp_table(dp, sorted_parcels, args.capacity)

print("\nSelected parcels:", ", ".join(p["id"] for p in selected))
print("Total weight:", sum(p["weight"] for p in selected), "/", args.capacity)
print("Total priority:", best_value)

stops = sorted({p["destination"] for p in selected})
dist, prev = graph.dijkstra(args.depot)
print("\nShortest paths from", args.depot)
for s in stops:
    print(f"{s}: {dist[s]:g} km  ({' -> '.join(Graph.build_path(prev, s))})")

order, total, legs = nearest_neighbor_route(graph, args.depot, stops)
print("\nRoute:", " -> ".join(order))
print("Total distance:", f"{total:g}", "km")