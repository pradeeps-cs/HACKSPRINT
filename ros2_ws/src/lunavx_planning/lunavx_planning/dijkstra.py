from __future__ import annotations

from heapq import heappop, heappush

from .grid_map import GridCell, GridMap


def dijkstra(
    grid: GridMap,
    start: GridCell,
    goal: GridCell,
) -> list[GridCell] | None:
    """Return the lowest-cost route with Dijkstra."""
    if not grid.is_valid(start) or not grid.is_valid(goal):
        return None

    queue: list[tuple[float, GridCell]] = [(0.0, start)]
    best_cost: dict[GridCell, float] = {start: 0.0}
    previous: dict[GridCell, GridCell] = {}

    while queue:
        cost, current = heappop(queue)
        if cost != best_cost[current]:
            continue
        if current == goal:
            return _reconstruct(previous, start, goal)

        for neighbor in grid.neighbors(current):
            candidate = cost + grid.edge_cost(current, neighbor)
            if candidate < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = candidate
                previous[neighbor] = current
                heappush(queue, (candidate, neighbor))

    return None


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
