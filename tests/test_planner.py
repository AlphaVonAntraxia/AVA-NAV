import unittest
from planner import plan_path

class PlannerTests(unittest.TestCase):
    def test_astar_finds_open_grid_shortest_path(self):
        result = plan_path(8, 6, (0, 0), (7, 5), algorithm="astar")
        self.assertTrue(result.found)
        self.assertEqual(result.cost, 12)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (7, 5))

    def test_dijkstra_matches_astar_cost(self):
        obstacles = {(3, y) for y in range(5) if y != 2}
        a = plan_path(8, 6, (0, 0), (7, 5), obstacles, "astar")
        d = plan_path(8, 6, (0, 0), (7, 5), obstacles, "dijkstra")
        self.assertTrue(a.found and d.found)
        self.assertEqual(a.cost, d.cost)

    def test_path_avoids_obstacles(self):
        obstacles = {(2, 0), (2, 1), (2, 2), (2, 3)}
        result = plan_path(6, 5, (0, 0), (5, 0), obstacles)
        self.assertTrue(result.found)
        self.assertTrue(all(cell not in obstacles for cell in result.path))

    def test_unreachable_goal(self):
        obstacles = {(1, 0), (0, 1)}
        result = plan_path(3, 3, (0, 0), (2, 2), obstacles)
        self.assertFalse(result.found)
        self.assertIsNone(result.cost)

    def test_rejects_blocked_start(self):
        with self.assertRaises(ValueError):
            plan_path(4, 4, (0, 0), (3, 3), {(0, 0)})

if __name__ == "__main__":
    unittest.main()
