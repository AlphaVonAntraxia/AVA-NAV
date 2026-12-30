
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
SUMMARY_FILE = ROOT / "results" / "benchmark_summary.csv"
OUTPUT_DIR = ROOT / "docs"
OUTPUT_DIR.mkdir(exist_ok=True)

with SUMMARY_FILE.open("r", newline="", encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))

if not rows:
    raise ValueError("The benchmark summary CSV is empty.")

# Organize benchmark data by grid configuration.
configs = {}

for row in rows:
    width = int(row["width"])
    height = int(row["height"])
    density = float(row["obstacle_density"]) * 100

    label = f"{width}x{height}\n{density:g}% obstacles"
    algorithm = row["algorithm"].strip().lower()

    configs.setdefault(label, {})[algorithm] = row

labels = list(configs.keys())

for label in labels:
    for algorithm in ("astar", "dijkstra"):
        if algorithm not in configs[label]:
            raise ValueError(f"Missing {algorithm} data for {label}")

x = list(range(len(labels)))
bar_width = 0.35

# Graph 1: Median expanded nodes.
astar_nodes = [
    float(configs[label]["astar"]["median_expanded_nodes"])
    for label in labels
]

dijkstra_nodes = [
    float(configs[label]["dijkstra"]["median_expanded_nodes"])
    for label in labels
]

plt.figure(figsize=(10, 6))
plt.bar(
    [i - bar_width / 2 for i in x],
    astar_nodes,
    bar_width,
    label="A*"
)
plt.bar(
    [i + bar_width / 2 for i in x],
    dijkstra_nodes,
    bar_width,
    label="Dijkstra"
)
plt.xticks(x, labels)
plt.ylabel("Median expanded nodes")
plt.title("Search Effort: A* vs Dijkstra")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "expanded_nodes.png", dpi=200)
plt.close()

# Graph 2: Median planning time.
astar_time = [
    float(configs[label]["astar"]["median_planning_time_ms"])
    for label in labels
]

dijkstra_time = [
    float(configs[label]["dijkstra"]["median_planning_time_ms"])
    for label in labels
]

plt.figure(figsize=(10, 6))
plt.bar(
    [i - bar_width / 2 for i in x],
    astar_time,
    bar_width,
    label="A*"
)
plt.bar(
    [i + bar_width / 2 for i in x],
    dijkstra_time,
    bar_width,
    label="Dijkstra"
)
plt.xticks(x, labels)
plt.ylabel("Median planning time (ms)")
plt.title("Planning Time: A* vs Dijkstra")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "planning_time.png", dpi=200)
plt.close()

# Graph 3: Pathfinding success rate.
astar_success = [
    float(configs[label]["astar"]["success_rate_percent"])
    for label in labels
]

dijkstra_success = [
    float(configs[label]["dijkstra"]["success_rate_percent"])
    for label in labels
]

plt.figure(figsize=(10, 6))
plt.plot(x, astar_success, marker="o", label="A*")
plt.plot(x, dijkstra_success, marker="o", label="Dijkstra")
plt.xticks(x, labels)
plt.ylabel("Successful maps (%)")
plt.ylim(0, 105)
plt.title("Pathfinding Success Rate")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "success_rate.png", dpi=200)
plt.close()

print("\nSuccessfully generated benchmark graphs:\n")

for filename in (
    "expanded_nodes.png",
    "planning_time.png",
    "success_rate.png",
):
    print(OUTPUT_DIR / filename)
