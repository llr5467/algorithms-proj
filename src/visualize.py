"""탐색 영역과 최종 경로를 나란히 그려 이미지로 저장한다."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from algorithms import astar, bfs, dijkstra
from grid import Grid, Node, make_grid, make_maze

FIGURES_PATH = Path("figures")
ALGORITHMS = (("BFS", bfs), ("Dijkstra", dijkstra), ("A*", astar))
COLORS = ListedColormap(("#ffffff", "#333333", "#f4d35e"))


def _draw_panel(axis, grid: Grid, start: Node, goal: Node, title: str, algorithm):
    trace: list[Node] = []
    path, cost, expanded = algorithm(grid, start, goal, trace=trace)
    display = [
        [1 if value == -1 else 0 for value in row]
        for row in grid
    ]
    for row, col in trace:
        if (row, col) not in (start, goal):
            display[row][col] = 2

    axis.imshow(display, cmap=COLORS, vmin=0, vmax=2, interpolation="none")
    if path:
        axis.plot(
            [col for _, col in path],
            [row for row, _ in path],
            color="#d62728",
            linewidth=1.5,
        )
    axis.scatter(start[1], start[0], marker="o", color="#2a9d8f", s=35, zorder=3)
    axis.scatter(goal[1], goal[0], marker="*", color="#264653", s=55, zorder=3)
    axis.set_title(f"{title}\nexpanded={expanded}, cost={cost}")
    axis.set_xlabel("Column")
    axis.set_ylabel("Row")
    axis.set_xticks([])
    axis.set_yticks([])


def _map(map_type: str):
    if map_type == "open":
        return make_grid(60, 0.0, weighted=False, seed=0)
    if map_type == "obs20":
        return make_grid(60, 0.20, weighted=False, seed=0)
    return make_maze(60, weighted=False, seed=0)


def visualize_map(map_type: str) -> Path:
    grid, start, goal = _map(map_type)
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    for axis, (name, algorithm) in zip(axes, ALGORITHMS):
        _draw_panel(axis, grid, start, goal, name, algorithm)
    fig.suptitle(f"{map_type} grid (n=60, seed=0)")
    fig.legend(
        handles=(
            Patch(facecolor="#ffffff", edgecolor="#888888", label="Open"),
            Patch(facecolor="#333333", label="Obstacle"),
            Patch(facecolor="#f4d35e", label="Expanded"),
            Line2D([0], [0], color="#d62728", label="Path"),
            Line2D(
                [0],
                [0],
                marker="o",
                color="w",
                markerfacecolor="#2a9d8f",
                label="Start",
            ),
            Line2D(
                [0],
                [0],
                marker="*",
                color="w",
                markerfacecolor="#264653",
                label="Goal",
            ),
        ),
        loc="lower center",
        ncol=6,
    )
    fig.tight_layout(rect=(0, 0.06, 1, 0.94))
    output = FIGURES_PATH / f"explore_{map_type}.png"
    fig.savefig(output, dpi=160)
    plt.close(fig)
    return output


def main() -> None:
    FIGURES_PATH.mkdir(parents=True, exist_ok=True)
    for map_type in ("open", "obs20", "maze"):
        print(f"Saved {visualize_map(map_type)}", flush=True)


if __name__ == "__main__":
    main()
