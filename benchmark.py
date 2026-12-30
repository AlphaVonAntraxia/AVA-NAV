
"""AVA-NAV: Reproducible A* vs Dijkstra benchmark.

Runs both planners on identical, seeded grid environments.
Exports individual results and aggregate median statistics.
"""

import csv
import random
import statistics
from pathlib import Path

from planner import plan_path


# Four environment configurations, 20 trials each = 80 maps.
CONFIGURATIONS = [
    (15, 15, 0.10),
    (28, 18, 0.20),
    (40, 30, 0.30),
    (50, 40, 0.35),
]

TRIALS_PER_CONFIGURATION = 20
BASE_SEED = 20261230

RESULTS_DIR = Path("results")
CSV_FILE = RESULTS_DIR / "benchmark_runs.csv"
SUMMARY_FILE = RESULTS_DIR / "benchmark_summary.csv"


def generate_environment(width, height, density, seed):
    """Create a reproducible random obstacle map."""
    rng = random.Random(seed)

    start = (0, 0)
    goal = (width - 1, height - 1)

    obstacles = set()

    for y in range(height):
        for x in range(width):
            cell = (x, y)

            if cell in (start, goal):
                continue

            if rng.random() < density:
                obstacles.add(cell)

    return start, goal, obstacles


def run_benchmark():
    RESULTS_DIR.mkdir(exist_ok=True)

    records = []
    total_maps = len(CONFIGURATIONS) * TRIALS_PER_CONFIGURATION

    print("=" * 65)
    print("AVA-NAV | A* vs DIJKSTRA BENCHMARK")
    print("=" * 65)
    print(f"Environments: {total_maps}")
    print(f"Runs per environment: 2")
    print(f"Total planner runs: {total_maps * 2}")
    print()

    map_number = 0

    for width, height, density in CONFIGURATIONS:
        for trial in range(1, TRIALS_PER_CONFIGURATION + 1):
            map_number += 1

            seed = BASE_SEED + map_number

            start, goal, obstacles = generate_environment(
                width, height, density, seed
            )

            # Alternate execution order to reduce systematic timing bias.
            algorithms = (
                ["astar", "dijkstra"]
                if trial % 2 == 1
                else ["dijkstra", "astar"]
            )

            for algorithm in algorithms:
                result = plan_path(
                    width=width,
                    height=height,
                    start=start,
                    goal=goal,
                    obstacles=obstacles,
                    algorithm=algorithm,
                )

                records.append({
                    "width": width,
                    "height": height,
                    "obstacle_density": density,
                    "trial": trial,
                    "seed": seed,
                    "algorithm": algorithm,
                    "success": result.found,
                    "path_cost": result.cost,
                    "expanded_nodes": len(result.explored),
                    "planning_time_ms": result.elapsed_ms,
                    "obstacle_count": len(obstacles),
                })

            print(
                f"Map {map_number:02d}/{total_maps}: "
                f"{width}x{height}, "
                f"density={density:.0%} completed"
            )

    # Export individual experiment records.
    fieldnames = list(records[0].keys())

    with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    # Calculate aggregate statistics.
    summaries = []

    for width, height, density in CONFIGURATIONS:
        for algorithm in ("astar", "dijkstra"):
            group = [
                record for record in records
                if record["width"] == width
                and record["height"] == height
                and record["obstacle_density"] == density
                and record["algorithm"] == algorithm
            ]

            successful = [
                record for record in group if record["success"]
            ]

            if successful:
                median_nodes = statistics.median(
                    record["expanded_nodes"] for record in successful
                )
                median_time = statistics.median(
                    record["planning_time_ms"] for record in successful
                )
                median_cost = statistics.median(
                    record["path_cost"] for record in successful
                )
            else:
                median_nodes = None
                median_time = None
                median_cost = None

            summaries.append({
                "width": width,
                "height": height,
                "obstacle_density": density,
                "algorithm": algorithm,
                "total_runs": len(group),
                "successful_runs": len(successful),
                "success_rate_percent": (
                    100 * len(successful) / len(group)
                ),
                "median_path_cost": median_cost,
                "median_expanded_nodes": median_nodes,
                "median_planning_time_ms": median_time,
            })

    summary_fields = list(summaries[0].keys())

    with SUMMARY_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=summary_fields)
        writer.writeheader()
        writer.writerows(summaries)

    print()
    print("=" * 65)
    print("BENCHMARK SUMMARY")
    print("=" * 65)

    for summary in summaries:
        print(
            f"{summary['width']}x{summary['height']} | "
            f"{summary['obstacle_density']:.0%} obstacles | "
            f"{summary['algorithm'].upper():8} | "
            f"Success: {summary['successful_runs']}/"
            f"{summary['total_runs']} | "
            f"Median nodes: {summary['median_expanded_nodes']} | "
            f"Median time: {summary['median_planning_time_ms']} ms"
        )

    print()
    print(f"Individual results: {CSV_FILE}")
    print(f"Aggregate results:  {SUMMARY_FILE}")
    print("Benchmark completed.")


if __name__ == "__main__":
    run_benchmark()
