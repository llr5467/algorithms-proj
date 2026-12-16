"""격자 경로 알고리즘의 실행 시간과 메모리를 측정해 CSV로 저장한다."""

import argparse
import csv
import gc
import statistics
import time
import tracemalloc
from pathlib import Path
from typing import Callable

from algorithms import astar, bfs, dijkstra
from grid import Grid, Node, make_grid, make_maze

MAP_TYPES = ("open0", "obs10", "obs20", "obs30", "maze")
ALGORITHMS = {
    "bfs": bfs,
    "dijkstra": dijkstra,
    "astar": astar,
}
CSV_FIELDS = (
    "n",
    "map_type",
    "weighted",
    "seed",
    "algorithm",
    "time_ms",
    "expanded",
    "peak_kb",
    "path_cost",
    "path_len",
)


def _make_map(
    n: int, map_type: str, weighted: bool, seed: int
) -> tuple[Grid, Node, Node]:
    if map_type == "maze":
        return make_maze(n, weighted, seed)
    obstacle_ratio = {
        "open0": 0.0,
        "obs10": 0.10,
        "obs20": 0.20,
        "obs30": 0.30,
    }[map_type]
    return make_grid(n, obstacle_ratio, weighted, seed)


def _measure_time(
    algorithm: Callable[[Grid, Node, Node], tuple[list[Node], int | float, int]],
    grid: Grid,
    start: Node,
    goal: Node,
    repetitions: int,
) -> tuple[float, tuple[list[Node], int | float, int]]:
    was_enabled = gc.isenabled()
    gc.disable()
    samples = []
    result = None
    try:
        for _ in range(repetitions):
            started = time.perf_counter()
            result = algorithm(grid, start, goal)
            samples.append((time.perf_counter() - started) * 1000)
    finally:
        if was_enabled:
            gc.enable()
    assert result is not None
    return statistics.median(samples), result


def _measure_peak(
    algorithm: Callable[[Grid, Node, Node], tuple[list[Node], int | float, int]],
    grid: Grid,
    start: Node,
    goal: Node,
) -> tuple[float, tuple[list[Node], int | float, int]]:
    tracemalloc.start()
    try:
        result = algorithm(grid, start, goal)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak / 1024, result


def run_experiments(quick: bool = False) -> Path:
    sizes = (50, 100) if quick else (50, 100, 200, 400, 800)
    seeds = range(3) if quick else range(10)
    total = len(sizes) * len(MAP_TYPES) * 2 * len(seeds)
    completed = 0
    output_path = Path("results") / "results.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for n in sizes:
            for map_type in MAP_TYPES:
                for weighted in (False, True):
                    for seed in seeds:
                        grid, start, goal = _make_map(n, map_type, weighted, seed)
                        for algorithm_name, algorithm in ALGORITHMS.items():
                            median_ms, _ = _measure_time(
                                algorithm, grid, start, goal, repetitions=5
                            )
                            peak_kb, memory_result = _measure_peak(
                                algorithm, grid, start, goal
                            )
                            path, path_cost, expanded = memory_result
                            writer.writerow(
                                {
                                    "n": n,
                                    "map_type": map_type,
                                    "weighted": weighted,
                                    "seed": seed,
                                    "algorithm": algorithm_name,
                                    "time_ms": median_ms,
                                    "expanded": expanded,
                                    "peak_kb": peak_kb,
                                    "path_cost": path_cost,
                                    "path_len": len(path),
                                }
                            )
                        completed += 1
                        print(
                            f"[{completed}/{total}] n={n}, map={map_type}, "
                            f"weighted={weighted}, seed={seed}",
                            flush=True,
                        )

    print(f"결과 저장: {output_path}")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--quick",
        action="store_true",
        help="n=50, 100 및 seed=0, 1, 2만 실행합니다.",
    )
    args = parser.parse_args()
    run_experiments(quick=args.quick)


if __name__ == "__main__":
    main()
