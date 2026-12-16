"""격자와 미로를 생성하고 인접 칸을 조회한다."""

import math
import random

Node = tuple[int, int]
Grid = list[list[int]]


def neighbors(grid: Grid, node: Node) -> list[Node]:
    """장애물이 아닌 상하좌우 칸을 고정된 순서로 반환한다."""
    row, col = node
    result = []
    for next_row, next_col in (
        (row - 1, col),
        (row + 1, col),
        (row, col - 1),
        (row, col + 1),
    ):
        if (
            0 <= next_row < len(grid)
            and 0 <= next_col < len(grid[0])
            and grid[next_row][next_col] != -1
        ):
            result.append((next_row, next_col))
    return result


def _validate_size(n: int) -> None:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n은 1 이상의 정수여야 합니다.")


def _connected(grid: Grid, start: Node, goal: Node) -> bool:
    pending = [start]
    visited = {start}
    while pending:
        node = pending.pop()
        if node == goal:
            return True
        for neighbor in neighbors(grid, node):
            if neighbor not in visited:
                visited.add(neighbor)
                pending.append(neighbor)
    return False


def make_grid(
    n: int, obstacle_ratio: float, weighted: bool, seed: int
) -> tuple[Grid, Node, Node]:
    """장애물 비율과 연결 조건을 만족하는 재현 가능한 격자를 만든다."""
    _validate_size(n)
    if not math.isfinite(obstacle_ratio) or not 0 <= obstacle_ratio <= 1:
        raise ValueError("obstacle_ratio는 0과 1 사이여야 합니다.")

    start = (0, 0)
    goal = (n - 1, n - 1)
    rng = random.Random(seed)
    grid = [
        [rng.randint(1, 9) if weighted else 0 for _ in range(n)]
        for _ in range(n)
    ]

    obstacle_count = round(obstacle_ratio * n * n)
    # 두 모서리 사이의 최단 단조 경로에는 2n-1칸이 필요하다.
    max_obstacles = n * n - (2 * n - 1)
    if obstacle_count > max_obstacles:
        raise ValueError("요청한 장애물 수로는 시작점과 목표점을 연결할 수 없습니다.")

    candidates = [
        (row, col)
        for row in range(n)
        for col in range(n)
        if (row, col) != start and (row, col) != goal
    ]
    while True:
        for row in range(n):
            for col in range(n):
                if (row, col) not in (start, goal):
                    grid[row][col] = rng.randint(1, 9) if weighted else 0
        for row, col in rng.sample(candidates, obstacle_count):
            grid[row][col] = -1
        if _connected(grid, start, goal):
            return grid, start, goal


def make_maze(n: int, weighted: bool, seed: int) -> tuple[Grid, Node, Node]:
    """스택 기반 재귀 백트래킹으로 시작점부터 목표점까지 미로를 만든다."""
    _validate_size(n)
    rng = random.Random(seed)
    grid = [[-1 for _ in range(n)] for _ in range(n)]
    coordinates = list(range(0, n, 2))
    if coordinates[-1] != n - 1:
        coordinates.append(n - 1)

    start = (0, 0)
    goal = (n - 1, n - 1)
    grid[start[0]][start[1]] = 0
    visited = {start}
    stack = [start]

    while stack:
        row, col = stack[-1]
        choices = []
        row_index = coordinates.index(row)
        col_index = coordinates.index(col)
        for next_row_index, next_col_index in (
            (row_index - 1, col_index),
            (row_index + 1, col_index),
            (row_index, col_index - 1),
            (row_index, col_index + 1),
        ):
            if (
                0 <= next_row_index < len(coordinates)
                and 0 <= next_col_index < len(coordinates)
            ):
                next_node = (
                    coordinates[next_row_index],
                    coordinates[next_col_index],
                )
                if next_node not in visited:
                    choices.append(next_node)

        if not choices:
            stack.pop()
            continue

        next_node = rng.choice(choices)
        next_row, next_col = next_node
        grid[next_row][next_col] = 0
        grid[(row + next_row) // 2][(col + next_col) // 2] = 0
        visited.add(next_node)
        stack.append(next_node)

    if weighted:
        for row in range(n):
            for col in range(n):
                if grid[row][col] != -1:
                    grid[row][col] = rng.randint(1, 9)

    return grid, start, goal
