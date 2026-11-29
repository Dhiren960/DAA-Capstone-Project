"""
data_gen.py - creates random parcel lists and connected road graphs
for the larger test datasets (Phase 4). A fixed seed makes results repeatable.
"""
import csv
import random
from graph import Graph


def generate_parcels(n, nodes, seed=42):
    rnd = random.Random(seed)
    destinations = [x for x in nodes if x != "Depot"]
    return [
        {
            "id": f"P{i + 1}",
            "weight": rnd.randint(1, 10),
            "priority": rnd.randint(10, 100),
            "deadline": rnd.randint(1, 30),
            "destination": rnd.choice(destinations),
        }
        for i in range(n)
    ]


def generate_graph(num_nodes, seed=42):
    """Connected random graph: a random spanning tree + extra roads."""
    rnd = random.Random(seed)
    names = ["Depot"] + [f"N{i}" for i in range(1, num_nodes)]
    g = Graph()
    for i in range(1, num_nodes):
        g.add_edge(names[i], names[rnd.randrange(i)], rnd.randint(1, 20))
    for _ in range(num_nodes * 2):                      # extra edges
        u, v = rnd.sample(names, 2)
        g.add_edge(u, v, rnd.randint(1, 20))
    return g, names


def save_parcels_csv(parcels, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "weight", "priority", "deadline", "destination"])
        w.writeheader()
        w.writerows(parcels)


def load_parcels_csv(path):
    with open(path, newline="") as f:
        return [
            {
                "id": r["id"],
                "weight": int(r["weight"]),
                "priority": int(r["priority"]),
                "deadline": int(r["deadline"]),
                "destination": r["destination"].strip(),
            }
            for r in csv.DictReader(f)
        ]
