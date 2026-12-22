from __future__ import annotations

from heapq import heappop, heappush
from math import hypot

from .grid_map import GridCell, GridMap


def astar(
    grid: GridMap,
    start: GridCell,
    goal: GridCell,
) -> list[GridCell] | None:
    """Return the lowest-cost route with A*."""
    if not grid.is_valid(start) or not grid.is_valid(goal):
        return None

    queue: list[tuple[float, float, GridCell]] = [
        (_heuristic(start, goal), 0.0, start)
    ]
    best_cost: dict[GridCell, float] = {start: 0.0}
    previous: dict[GridCell, GridCell] = {}

    while queue:
        _, cost, current = heappop(queue)
        if cost != best_cost[current]:
            continue
        if current == goal:
            return _reconstruct(previous, start, goal)

        for neighbor in grid.neighbors(current):
            candidate = cost + grid.edge_cost(current, neighbor)
            if candidate < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = candidate
                previous[neighbor] = current
                priority = candidate + _heuristic(neighbor, goal)
                heappush(queue, (priority, candidate, neighbor))

    return None


def _heuristic(start: GridCell, goal: GridCell) -> float:
    return hypot(start[0] - goal[0], start[1] - goal[1])


def _reconstruct(
    previous: dict[GridCell, GridCell],
    start: GridCell,
    goal: GridCell,
) -> list[GridCell]:
    path = [goal]
    current = goal
    while current != start:
        current = previous[current]
        path.append(current)
    path.reverse()
    return path
