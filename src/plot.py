"""실험 결과와 작은 입력의 재측정 결과를 그래프로 저장한다."""

import csv
import gc
import statistics
import time
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from algorithms import astar, bfs, dijkstra
from grid import make_grid, make_maze

RESULTS_PATH = Path("results/results.csv")
FIGURES_PATH = Path("figures")
MAP_TYPES = ("open0", "obs10", "obs20", "obs30", "maze")
ALGORITHM_NAMES = ("bfs", "dijkstra", "astar")
SMALL_N_VALUES = tuple(range(10, 101, 5))


def read_results(path: Path = RESULTS_PATH) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as csv_file:
        rows = list(csv.DictReader(csv_file))
    for row in rows:
        row["n"] = int(row["n"])
        row["weighted"] = row["weighted"].lower() == "true"
        row["seed"] = int(row["seed"])
        for field in ("time_ms", "peak_kb", "path_cost"):
            row[field] = float(row[field])
        row["expanded"] = int(row["expanded"])
        row["path_len"] = int(row["path_len"])
    return rows


def _seed_statistics(rows, value_field, weighted):
    per_seed = defaultdict(list)
    for row in rows:
        if row["weighted"] == weighted:
            key = (row["n"], row["algorithm"], row["seed"])
            per_seed[key].append(row[value_field])

    by_series = defaultdict(list)
    for (n, algorithm, _), values in per_seed.items():
        by_series[(n, algorithm)].append(statistics.mean(values))

    summary = {}
    for key, values in by_series.items():
        deviation = statistics.stdev(values) if len(values) > 1 else 0.0
        summary[key] = (statistics.mean(values), deviation)
    return summary


def plot_time_vs_n(rows) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    for axis, weighted in zip(axes, (False, True)):
        summary = _seed_statistics(rows, "time_ms", weighted)
        for algorithm in ALGORITHM_NAMES:
            sizes = sorted(n for n, name in summary if name == algorithm)
            if not sizes:
                continue
            means = [summary[(n, algorithm)][0] for n in sizes]
            deviations = [summary[(n, algorithm)][1] for n in sizes]
            lower = [max(mean - deviation, 1e-9) for mean, deviation in zip(means, deviations)]
            upper = [mean + deviation for mean, deviation in zip(means, deviations)]
            axis.plot(sizes, means, marker="o", label=algorithm)
            axis.fill_between(sizes, lower, upper, alpha=0.18)
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_title(f"weighted={weighted}")
        axis.set_xlabel("Grid size n")
        axis.grid(True, which="both", alpha=0.25)
        axis.legend()
    axes[0].set_ylabel("Median runtime (ms), mean +/- std across seeds")
    fig.suptitle("Runtime vs. grid size (map types averaged)")
    fig.tight_layout()
    fig.savefig(FIGURES_PATH / "time_vs_n.png", dpi=160)
    plt.close(fig)


def plot_memory_vs_n(rows) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    for axis, weighted in zip(axes, (False, True)):
        summary = _seed_statistics(rows, "peak_kb", weighted)
        for algorithm in ALGORITHM_NAMES:
            sizes = sorted(n for n, name in summary if name == algorithm)
            if not sizes:
                continue
            means = [summary[(n, algorithm)][0] for n in sizes]
            deviations = [summary[(n, algorithm)][1] for n in sizes]
            lower = [max(mean - deviation, 1e-9) for mean, deviation in zip(means, deviations)]
            upper = [mean + deviation for mean, deviation in zip(means, deviations)]
            axis.plot(sizes, means, marker="o", label=algorithm)
            axis.fill_between(sizes, lower, upper, alpha=0.18)
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_title(f"weighted={weighted}")
        axis.set_xlabel("Grid size n")
        axis.grid(True, which="both", alpha=0.25)
        axis.legend()
    axes[0].set_ylabel("Peak traced memory (KB)")
    fig.suptitle("Peak memory vs. grid size (map types averaged)")
    fig.tight_layout()
    fig.savefig(FIGURES_PATH / "memory_vs_n.png", dpi=160)
    plt.close(fig)


def _measure_n200_expanded():
    algorithms = {"bfs": bfs, "dijkstra": dijkstra, "astar": astar}
    samples = defaultdict(list)
    obstacle_ratios = {
        "open0": 0.0,
        "obs10": 0.10,
        "obs20": 0.20,
        "obs30": 0.30,
    }
    for map_type in MAP_TYPES:
        for seed in range(3):
            if map_type == "maze":
                grid, start, goal = make_maze(200, weighted=False, seed=seed)
            else:
                grid, start, goal = make_grid(
                    200, obstacle_ratios[map_type], weighted=False, seed=seed
                )
            for name, algorithm in algorithms.items():
                _, _, expanded = algorithm(grid, start, goal)
                samples[(map_type, name)].append(expanded)
    print("n=200 data missing; measured unweighted samples for expanded_by_map.")
    return samples


def plot_expanded_by_map(rows) -> None:
    records = [row for row in rows if row["n"] == 200 and not row["weighted"]]
    available = {(row["map_type"], row["algorithm"]) for row in records}
    complete = {
        (map_type, algorithm)
        for map_type in MAP_TYPES
        for algorithm in ALGORITHM_NAMES
    }
    if complete <= available:
        samples = defaultdict(list)
        for row in records:
            samples[(row["map_type"], row["algorithm"])].append(row["expanded"])
    else:
        samples = _measure_n200_expanded()

    fig, axis = plt.subplots(figsize=(10, 5))
    width = 0.24
    positions = list(range(len(MAP_TYPES)))
    for index, algorithm in enumerate(ALGORITHM_NAMES):
        means = [
            statistics.mean(samples[(map_type, algorithm)])
            for map_type in MAP_TYPES
        ]
        offsets = [position + (index - 1) * width for position in positions]
        axis.bar(offsets, means, width=width, label=algorithm)
    axis.set_xticks(positions, MAP_TYPES)
    axis.set_ylabel("Expanded nodes")
    axis.set_title("Expanded nodes by map type (n=200, unweighted)")
    axis.grid(axis="y", alpha=0.25)
    axis.legend()
    fig.tight_layout()
    fig.savefig(FIGURES_PATH / "expanded_by_map.png", dpi=160)
    plt.close(fig)


def plot_bfs_cost_ratio(rows) -> None:
    optimal_costs = {
        (row["n"], row["map_type"], row["seed"]): row["path_cost"]
        for row in rows
        if row["weighted"] and row["algorithm"] == "dijkstra"
    }
    ratios = defaultdict(list)
    for row in rows:
        if row["weighted"] and row["algorithm"] == "bfs":
            key = (row["n"], row["map_type"], row["seed"])
            ratios[row["map_type"]].append(row["path_cost"] / optimal_costs[key])
    values = [ratios[map_type] for map_type in MAP_TYPES]
    fig, axis = plt.subplots(figsize=(9, 5))
    axis.boxplot(values)
    axis.set_xticks(range(1, len(MAP_TYPES) + 1), MAP_TYPES)
    axis.set_ylabel("BFS path cost / Dijkstra path cost")
    axis.set_title("BFS cost ratio on weighted grids")
    axis.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURES_PATH / "bfs_cost_ratio.png", dpi=160)
    plt.close(fig)


def _make_small_map(n, map_type, weighted, seed):
    if map_type == "open0":
        obstacle_ratio = 0.0
    else:
        obstacle_ratio = 0.20
    return make_grid(n, obstacle_ratio, weighted, seed)


def measure_small_n():
    algorithms = {"bfs": bfs, "dijkstra": dijkstra, "astar": astar}
    samples = defaultdict(list)
    for n in SMALL_N_VALUES:
        for map_type in ("open0", "obs20"):
            for weighted in (False, True):
                for seed in range(3):
                    grid, start, goal = _make_small_map(n, map_type, weighted, seed)
                    for name, algorithm in algorithms.items():
                        was_enabled = gc.isenabled()
                        gc.disable()
                        timings = []
                        try:
                            for _ in range(5):
                                started = time.perf_counter()
                                algorithm(grid, start, goal)
                                timings.append((time.perf_counter() - started) * 1000)
                        finally:
                            if was_enabled:
                                gc.enable()
                        samples[(n, weighted, name)].append(
                            statistics.median(timings)
                        )
    return samples


def plot_small_n_time() -> None:
    samples = measure_small_n()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    for axis, weighted in zip(axes, (False, True)):
        for algorithm in ALGORITHM_NAMES:
            means = [
                statistics.mean(samples[(n, weighted, algorithm)])
                for n in SMALL_N_VALUES
            ]
            axis.plot(SMALL_N_VALUES, means, marker="o", markersize=3, label=algorithm)
        axis.set_title(f"weighted={weighted}")
        axis.set_xlabel("Grid size n")
        axis.grid(True, alpha=0.25)
        axis.legend()
    axes[0].set_ylabel("Median runtime (ms), averaged over maps and seeds")
    fig.suptitle("Small-grid runtime (open0 and obs20, seeds 0-2)")
    fig.tight_layout()
    fig.savefig(FIGURES_PATH / "small_n_time.png", dpi=160)
    plt.close(fig)


def main() -> None:
    rows = read_results()
    FIGURES_PATH.mkdir(parents=True, exist_ok=True)
    plot_time_vs_n(rows)
    plot_expanded_by_map(rows)
    plot_memory_vs_n(rows)
    plot_bfs_cost_ratio(rows)
    plot_small_n_time()
    print(f"Figures saved to {FIGURES_PATH}/")


if __name__ == "__main__":
    main()
