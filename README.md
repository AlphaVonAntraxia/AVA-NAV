# AVA-NAV
## Autonomous Navigation and Path-Planning Simulator

AVA-NAV is an educational 2D grid-world simulator for exploring autonomous mobile-robot path planning. This version uses Pygame for visualization and retains an independently implemented planning engine for A* and Dijkstra.

### Current implementation
- A* path planning with Manhattan-distance heuristic.
- Dijkstra baseline (zero heuristic).
- Four-directional, unit-cost grid movement.
- Interactive obstacle editing and start/goal placement.
- Search exploration and route visualization.
- Animated movement along a computed route.
- Simplified dynamic-obstacle insertion followed by replanning.
- Random obstacle-map generation.
- Planning metrics: path cost, expanded nodes, and elapsed planning time.

### Setup
Python 3.9 or later is recommended.

```bash
python -m pip install -r requirements.txt
python main.py
```

### Controls
- Click the grid to edit obstacles, set start, or set goal (choose the mode in the right panel).
- Choose A* or Dijkstra in the right panel.
- Use **Plan route** to compute a route.
- Use **Animate robot** to animate movement.
- Use **Dynamic obstacle demo** to insert an obstacle on the current route and replan.
- Use **Random environment** to generate a map; **Clear obstacles** to reset it.
- Keyboard shortcuts: `Space` plans; `A` selects A*; `D` selects Dijkstra; `Esc` exits.

### Algorithms
A* prioritizes nodes by `f(n) = g(n) + h(n)`, where `g(n)` is the path cost from the start and `h(n)` is Manhattan distance to the goal. With four-directional movement and unit edge costs, Manhattan distance is admissible and consistent.

Dijkstra uses `h(n) = 0`. Both methods return an optimal shortest path on this grid model when a path exists.

### Metrics and experimental caution
- **Path cost:** number of moves in the returned path.
- **Expanded nodes:** unique cells removed from the priority queue and processed.
- **Planning time:** wall-clock duration measured with `time.perf_counter()`.

Timing is machine- and run-dependent. A single run is not sufficient evidence for a general performance claim. A later benchmark module should use repeated trials, fixed map seeds, identical environments, and report summary statistics.

### Model assumptions and limitations
The simulator is a discrete grid abstraction with four-directional movement and uniform edge costs. It does not model continuous robot dynamics, wheel/motor control, localization uncertainty, sensor noise, robot footprint, or physical collision avoidance. The dynamic-obstacle demo inserts a known obstacle and replans; it is not a real sensor pipeline.

### Tests
Run the planner unit tests:

```bash
python -m unittest discover -s tests -v
```

### Project structure
AVA-NAV/
├── main.py
├── planner.py
├── benchmark.py
├── generate_graphs.py
├── tests/
│   └── test_planner.py
├── results/
│   ├── benchmark_runs.csv
│   └── benchmark_summary.csv
├── docs/
│   ├── expanded_nodes.png
│   ├── planning_time.png
│   └── success_rate.png
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore

AVA-NAV
Autonomous Navigation and Path-Planning Simulator
AVA-NAV is an educational 2D grid-world simulator for exploring autonomous mobile-robot path planning. This version uses Pygame for visualization and retains an independently implemented planning engine for A* and Dijkstra.

Current implementation
A* path planning with Manhattan-distance heuristic.
Dijkstra baseline (zero heuristic).
Four-directional, unit-cost grid movement.
Interactive obstacle editing and start/goal placement.
Search exploration and route visualization.
Animated movement along a computed route.
Simplified dynamic-obstacle insertion followed by replanning.
Random obstacle-map generation.
Planning metrics: path cost, expanded nodes, and elapsed planning time.
Setup
Python 3.9 or later is recommended.

python -m pip install -r requirements.txt
python main.py
Controls
Click the grid to edit obstacles, set start, or set goal (choose the mode in the right panel).
Choose A* or Dijkstra in the right panel.
Use Plan route to compute a route.
Use Animate robot to animate movement.
Use Dynamic obstacle demo to insert an obstacle on the current route and replan.
Use Random environment to generate a map; Clear obstacles to reset it.
Keyboard shortcuts: Space plans; A selects A*; D selects Dijkstra; Esc exits.
Algorithms
A* prioritizes nodes by f(n) = g(n) + h(n), where g(n) is the path cost from the start and h(n) is Manhattan distance to the goal. With four-directional movement and unit edge costs, Manhattan distance is admissible and consistent.

Dijkstra uses h(n) = 0. Both methods return an optimal shortest path on this grid model when a path exists.

Metrics and experimental caution
Path cost: number of moves in the returned path.
Expanded nodes: unique cells removed from the priority queue and processed.
Planning time: wall-clock duration measured with time.perf_counter().
Timing is machine- and run-dependent. A single run is not sufficient evidence for a general performance claim. A later benchmark module should use repeated trials, fixed map seeds, identical environments, and report summary statistics.

Model assumptions and limitations
The simulator is a discrete grid abstraction with four-directional movement and uniform edge costs. It does not model continuous robot dynamics, wheel/motor control, localization uncertainty, sensor noise, robot footprint, or physical collision avoidance. The dynamic-obstacle demo inserts a known obstacle and replans; it is not a real sensor pipeline.

Tests
Run the planner unit tests:

python -m unittest discover -s tests -v
Project structure
AVA-NAV/
├── main.py
├── planner.py
├── tests/
│   └── test_planner.py
├── requirements.txt
├── README.md
└── LICENSE
Research direction
The next experimental stage is a reproducible A* versus Dijkstra benchmark across fixed map seeds, grid sizes, and obstacle densities. Results should report success rate, path cost, expanded nodes, and planning-time distributions. No comparative performance conclusions should be drawn until those experiments are run.

Benchmark Results
AVA-NAV compares A* and Dijkstra across four grid configurations, using 20 randomized trials per configuration.

1. Search Effort
Comparison of median expanded nodes.

Search Effort

2. Planning Time
Comparison of median planning time.

Planning Time

3. Pathfinding Success Rate
Percentage of randomly generated maps successfully solved.

Success Rate

## Benchmark Results

AVA-NAV compares A* and Dijkstra across four grid configurations,
using 20 randomized trials per configuration.

### 1. Search Effort

Comparison of median expanded nodes.

![Search Effort](docs/expanded_nodes.png)

### 2. Planning Time

Comparison of median planning time.

![Planning Time](docs/planning_time.png)

### 3. Pathfinding Success Rate

Percentage of randomly generated maps successfully solved.

![Success Rate](docs/success_rate.png)