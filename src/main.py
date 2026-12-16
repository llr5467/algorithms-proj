"""실행: make run-py"""

import argparse

from algorithms import astar, bfs, dijkstra
from grid import make_grid
from sort import bubble_sort


def _run_grid_demo(
    size: int, obstacle_ratio: float, weighted: bool, seed: int
) -> None:
    grid, start, goal = make_grid(size, obstacle_ratio, weighted, seed)
    for name, algorithm in (("BFS", bfs), ("Dijkstra", dijkstra), ("A*", astar)):
        path, cost, expanded = algorithm(grid, start, goal)
        print(f"{name}: cost={cost}, expanded={expanded}, path={path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--grid",
        action="store_true",
        help="격자에서 BFS, Dijkstra, A*를 실행합니다.",
    )
    parser.add_argument("--size", type=int, default=10, help="격자 한 변의 크기")
    parser.add_argument(
        "--obstacle-ratio",
        type=float,
        default=0.2,
        help="장애물 비율 (0~1)",
    )
    parser.add_argument(
        "--weighted",
        action="store_true",
        help="칸 비용을 1~9로 설정합니다.",
    )
    parser.add_argument("--seed", type=int, default=0, help="난수 시드")
    args = parser.parse_args()

    if args.grid:
        _run_grid_demo(args.size, args.obstacle_ratio, args.weighted, args.seed)
    else:
        a = [6, 8, 5, 9, 10, 1, 7, 2, 4, 3]
        bubble_sort(a)
        print("sorted:", " ".join(str(x) for x in a))
