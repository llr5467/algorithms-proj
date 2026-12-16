"""격자에서 BFS, Dijkstra, A* 경로 탐색을 수행한다."""

import heapq
import itertools
import math
from collections import deque

from grid import Grid, Node, neighbors


def _cell_cost(grid: Grid, node: Node) -> int:
    value = grid[node[0]][node[1]]
    return 1 if value == 0 else value


def _reconstruct_path(
    previous: dict[Node, Node], start: Node, goal: Node
) -> list[Node]:
    path = [goal]
    while path[-1] != start:
        path.append(previous[path[-1]])
    path.reverse()
    return path


def bfs(
    grid: Grid,
    start: Node,
    goal: Node,
    trace: list[Node] | None = None,
) -> tuple[list[Node], int | float, int]:
    """가중치를 무시하고 이동 칸 수가 가장 적은 경로를 찾는다."""
    pending = deque([start])
    visited = {start}
    previous: dict[Node, Node] = {}
    expanded = 0

    while pending:
        node = pending.popleft()
        expanded += 1
        if trace is not None:
            trace.append(node)
        if node == goal:
            path = _reconstruct_path(previous, start, goal)
            return path, sum(_cell_cost(grid, step) for step in path[1:]), expanded
        for neighbor in neighbors(grid, node):
            if neighbor not in visited:
                visited.add(neighbor)
                previous[neighbor] = node
                pending.append(neighbor)

    return [], math.inf, expanded


def _best_first_search(
    grid: Grid,
    start: Node,
    goal: Node,
    use_heuristic: bool,
    trace: list[Node] | None = None,
) -> tuple[list[Node], int | float, int]:
    min_cost = min(
        _cell_cost(grid, (row, col))
        for row in range(len(grid))
        for col in range(len(grid[0]))
        if grid[row][col] != -1
    )

    def heuristic(node: Node) -> int:
        if not use_heuristic:
            return 0
        return (abs(node[0] - goal[0]) + abs(node[1] - goal[1])) * min_cost

    counter = itertools.count()
    start_h = heuristic(start)
    pending = [(start_h, start_h, next(counter), start)]
    distances = {start: 0}
    previous: dict[Node, Node] = {}
    expanded = 0

    while pending:
        priority, _, _, node = heapq.heappop(pending)
        cost_so_far = distances[node]
        if priority != cost_so_far + heuristic(node):
            continue
        expanded += 1
        if trace is not None:
            trace.append(node)
        if node == goal:
            path = _reconstruct_path(previous, start, goal)
            return path, cost_so_far, expanded

        for neighbor in neighbors(grid, node):
            next_cost = cost_so_far + _cell_cost(grid, neighbor)
            if next_cost < distances.get(neighbor, math.inf):
                distances[neighbor] = next_cost
                previous[neighbor] = node
                h = heuristic(neighbor)
                heapq.heappush(
                    pending,
                    (next_cost + h, h, next(counter), neighbor),
                )

    return [], math.inf, expanded


def dijkstra(
    grid: Grid,
    start: Node,
    goal: Node,
    trace: list[Node] | None = None,
) -> tuple[list[Node], int | float, int]:
    """칸 비용 합이 최소인 경로를 찾는다."""
    return _best_first_search(grid, start, goal, use_heuristic=False, trace=trace)


def astar(
    grid: Grid,
    start: Node,
    goal: Node,
    trace: list[Node] | None = None,
) -> tuple[list[Node], int | float, int]:
    """맨해튼 거리 기반 휴리스틱으로 최소 비용 경로를 찾는다."""
    return _best_first_search(grid, start, goal, use_heuristic=True, trace=trace)
