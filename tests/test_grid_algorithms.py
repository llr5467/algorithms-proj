"""격자 경로 알고리즘과 격자 생성 테스트."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from algorithms import astar, bfs, dijkstra  # noqa: E402
from grid import make_grid, make_maze, neighbors  # noqa: E402


class TestGridAlgorithms(unittest.TestCase):
    def test_weighted_search_distinguishes_bfs_from_optimal_search(self):
        grid = [[0, 9, 1], [1, 1, 1]]
        start = (0, 0)
        goal = (0, 2)

        bfs_path, bfs_cost, _ = bfs(grid, start, goal)
        dijkstra_path, dijkstra_cost, _ = dijkstra(grid, start, goal)
        astar_path, astar_cost, _ = astar(grid, start, goal)

        self.assertEqual(len(bfs_path), 3)
        self.assertEqual(bfs_cost, 10)
        self.assertEqual(dijkstra_cost, 4)
        self.assertEqual(astar_cost, dijkstra_cost)
        for path in (bfs_path, dijkstra_path, astar_path):
            self.assertEqual(path[0], start)
            self.assertEqual(path[-1], goal)
            self.assertTrue(
                all(
                    second in neighbors(grid, first)
                    for first, second in zip(path, path[1:])
                )
            )

    def test_unreachable_goal_returns_infinity(self):
        grid = [[0, -1, 1]]

        for algorithm in (bfs, dijkstra, astar):
            with self.subTest(algorithm=algorithm.__name__):
                trace = []
                path, cost, expanded = algorithm(
                    grid, (0, 0), (0, 2), trace=trace
                )
                self.assertEqual(path, [])
                self.assertTrue(math.isinf(cost))
                self.assertEqual(expanded, 1)
                self.assertEqual(len(trace), expanded)

    def test_start_equal_to_goal_has_zero_cost(self):
        grid = [[0]]

        for algorithm in (bfs, dijkstra, astar):
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(algorithm(grid, (0, 0), (0, 0)), ([(0, 0)], 0, 1))

    def test_map_generators_are_reproducible(self):
        self.assertEqual(
            make_grid(12, 0.2, weighted=True, seed=7),
            make_grid(12, 0.2, weighted=True, seed=7),
        )
        self.assertEqual(
            make_maze(12, weighted=True, seed=7),
            make_maze(12, weighted=True, seed=7),
        )


if __name__ == "__main__":
    unittest.main()
