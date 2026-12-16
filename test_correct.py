"""BFS, Dijkstra, A*와 격자 생성의 정확성을 검사한다."""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from algorithms import astar, bfs, dijkstra
from grid import make_grid, make_maze, neighbors


def check_path(grid, start, goal, path):
    assert path, "경로가 비어 있습니다."
    assert path[0] == start
    assert path[-1] == goal
    for first, second in zip(path, path[1:]):
        assert second in neighbors(grid, first), f"인접하지 않은 경로 구간: {first}, {second}"


def check_result(grid, start, goal, result):
    path, cost, expanded = result
    check_path(grid, start, goal, path)
    expected_cost = sum(
        grid[row][col] if grid[row][col] > 0 else 1 for row, col in path[1:]
    )
    assert cost == expected_cost, f"경로 비용 불일치: 반환={cost}, 실제={expected_cost}"
    assert expanded >= 1


def run_tests():
    rng = random.Random(20261206)

    trace_grid = [[0, 0, 0], [0, -1, 0], [0, 0, 0]]
    for algorithm in (bfs, dijkstra, astar):
        baseline = algorithm(trace_grid, (0, 0), (2, 2))
        trace = []
        traced_result = algorithm(trace_grid, (0, 0), (2, 2), trace=trace)
        path, _, expanded = traced_result
        assert traced_result == baseline
        check_path(trace_grid, (0, 0), (2, 2), path)
        assert len(trace) == expanded
        assert trace[0] == (0, 0) and trace[-1] == (2, 2)

    for index in range(100):
        size = rng.randint(20, 60)
        if index % 10 == 0:
            grid, start, goal = make_maze(size, weighted=False, seed=index)
        else:
            grid, start, goal = make_grid(
                size, rng.uniform(0, 0.30), weighted=False, seed=index
            )
        results = (
            bfs(grid, start, goal),
            dijkstra(grid, start, goal),
            astar(grid, start, goal),
        )
        for result in results:
            check_result(grid, start, goal, result)
        assert results[0][1] == results[1][1] == results[2][1], (
            f"비가중치 격자의 비용 불일치: seed={index}, "
            f"BFS={results[0][1]}, Dijkstra={results[1][1]}, A*={results[2][1]}"
        )

    for index in range(100):
        size = rng.randint(20, 60)
        grid, start, goal = make_grid(
            size, rng.uniform(0, 0.30), weighted=True, seed=1000 + index
        )
        bfs_result = bfs(grid, start, goal)
        dijkstra_result = dijkstra(grid, start, goal)
        astar_result = astar(grid, start, goal)
        for result in (bfs_result, dijkstra_result, astar_result):
            check_result(grid, start, goal, result)
        assert dijkstra_result[1] == astar_result[1], (
            f"가중치 격자의 최적 비용 불일치: seed={index}"
        )
        assert bfs_result[1] >= dijkstra_result[1], (
            f"BFS 비용이 Dijkstra보다 작음: seed={index}"
        )

    print("ALL PASSED")


if __name__ == "__main__":
    run_tests()
