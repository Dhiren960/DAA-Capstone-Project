"""
graph.py  -  Phase 3: Route Maker and Graph Processing

* Graph stored as an ADJACENCY LIST (dict of dict): graph[u][v] = distance in km
* Dijkstra's algorithm (min-heap)       -> shortest path between two points
* Nearest-Neighbour heuristic for TSP   -> overall delivery route (approximation)
"""
import csv
import heapq


class Graph:
    def __init__(self):
        self.adj = {}

    def add_edge(self, u, v, w):
        """Roads are two-way, so we add the edge in both directions."""
        self.adj.setdefault(u, {})[v] = w
        self.adj.setdefault(v, {})[u] = w

    @classmethod
    def from_csv(cls, path):
        g = cls()
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                g.add_edge(row["from"].strip(), row["to"].strip(), float(row["distance"]))
        return g

    # ------------------------------------------------------------------
    def dijkstra(self, source):
        """
        Shortest distance from `source` to every node.
        Returns (dist, prev). Time O((V + E) log V) with a binary heap.
        """
        dist = {node: float("inf") for node in self.adj}
        prev = {node: None for node in self.adj}
        dist[source] = 0
        heap = [(0, source)]

        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:               # stale entry, skip
                continue
            for v, w in self.adj[u].items():
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        return dist, prev

    @staticmethod
    def build_path(prev, target):
        """Walk back through `prev` to rebuild the actual path."""
        path = []
        while target is not None:
            path.append(target)
            target = prev[target]
        return path[::-1]

    def shortest_path(self, source, target):
        dist, prev = self.dijkstra(source)
        return dist[target], self.build_path(prev, target)


# ----------------------------------------------------------------------
def nearest_neighbor_route(graph, depot, stops):
    """
    Nearest-Neighbour TSP approximation.
    Start at the depot, repeatedly go to the closest unvisited stop,
    finally return to the depot.

    Distances between stops come from Dijkstra (real road distances).
    Time O(k * (V+E) log V) for Dijkstra runs + O(k^2) for the selection.
    NOTE: it is a heuristic - the route is NOT guaranteed to be the shortest.

    Returns (order, total_distance, legs)
        order : list of stops in visiting order (depot first and last)
        legs  : list of (from, to, distance, full_path)
    """
    unvisited = set(stops) - {depot}
    order = [depot]
    legs = []
    total = 0.0
    current = depot

    while unvisited:
        dist, prev = graph.dijkstra(current)
        nxt = min(unvisited, key=lambda s: (dist[s], s))   # closest stop
        legs.append((current, nxt, dist[nxt], Graph.build_path(prev, nxt)))
        total += dist[nxt]
        order.append(nxt)
        unvisited.remove(nxt)
        current = nxt

    # return to depot
    dist, prev = graph.dijkstra(current)
    legs.append((current, depot, dist[depot], Graph.build_path(prev, depot)))
    total += dist[depot]
    order.append(depot)

    return order, total, legs
