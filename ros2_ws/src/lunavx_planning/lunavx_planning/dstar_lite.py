from __future__ import annotations

from heapq import heappop, heappush
from itertools import count
from math import hypot

from .grid_map import GridCell, GridMap


class DStarLite:
    """Incremental replanning for changed terrain costs."""

    def __init__(
        self,
        grid: GridMap,
        start: GridCell,
        goal: GridCell,
    ) -> None:
        if not grid.is_valid(start) or not grid.is_valid(goal):
            raise ValueError("Start and goal must be valid grid cells.")

        self.grid = grid
        self.start = start
        self.goal = goal
        self.km = 0.0
        self.g: dict[GridCell, float] = {}
        self.rhs: dict[GridCell, float] = {}
        self.heap: list[tuple[float, float, int, GridCell]] = []
        self.open_set: dict[GridCell, tuple[float, float, int]] = {}
        self.counter = count()

        self.rhs[self.goal] = 0.0
        self._update_vertex(self.goal)
        self._compute_shortest_path()

    def replan(
        self,
        *,
        new_start: GridCell | None = None,
        changed_cells: list[GridCell] | None = None,
    ) -> list[GridCell] | None:
        """Update changed terrain and return a route from the current start."""
        if new_start is not None:
            if not self.grid.is_valid(new_start):
                raise ValueError("New start must be a valid grid cell.")
            self.km += self._heuristic(self.start, new_start)
            self.start = new_start

        affected = set(changed_cells or [])
        for cell in list(affected):
            affected.update(self.grid.adjacent(cell))

        for cell in affected:
            self._update_vertex(cell)

        self._compute_shortest_path()
        return self._extract_path()

    def _update_vertex(self, cell: GridCell) -> None:
        if cell != self.goal:
            self.rhs[cell] = min(
                (
                    self.grid.edge_cost(cell, neighbor)
                    + self.g.get(neighbor, float("inf"))
                    for neighbor in self.grid.neighbors(cell)
                ),
                default=float("inf"),
            )

        if cell in self.open_set:
            del self.open_set[cell]

        if self.g.get(cell, float("inf")) != self.rhs.get(
            cell,
            float("inf"),
        ):
            self._insert(cell)

    def _insert(self, cell: GridCell) -> None:
        key = self._calculate_key(cell)
        sequence = next(self.counter)
        entry = (key[0], key[1], sequence, cell)
        self.open_set[cell] = (key[0], key[1], sequence)
        heappush(self.heap, entry)

    def _calculate_key(
        self,
        cell: GridCell,
    ) -> tuple[float, float]:
        minimum = min(
            self.g.get(cell, float("inf")),
            self.rhs.get(cell, float("inf")),
        )
        return (
            minimum + self._heuristic(self.start, cell) + self.km,
            minimum,
        )

    def _compute_shortest_path(self) -> None:
        while self._top_key() < self._calculate_key(self.start) or (
            self.rhs.get(self.start, float("inf"))
            != self.g.get(self.start, float("inf"))
        ):
            old_key = self._pop()
            if old_key is None:
                break

            cell = old_key[3]
            old_priority = (old_key[0], old_key[1])
            current_priority = self._calculate_key(cell)
            if old_priority < current_priority:
                self._insert(cell)
            elif self.g.get(cell, float("inf")) > self.rhs.get(
                cell,
                float("inf"),
            ):
                self.g[cell] = self.rhs.get(cell, float("inf"))
                for predecessor in self.grid.neighbors(cell):
                    self._update_vertex(predecessor)
            else:
                self.g[cell] = float("inf")
                affected = set(self.grid.neighbors(cell))
                affected.add(cell)
                for predecessor in affected:
                    self._update_vertex(predecessor)

    def _pop(self) -> tuple[float, float, int, GridCell] | None:
        while self.heap:
            entry = heappop(self.heap)
            cell = entry[3]
            current = self.open_set.get(cell)
            if current == (entry[0], entry[1], entry[2]):
                del self.open_set[cell]
                return entry
        return None

    def _top_key(self) -> tuple[float, float]:
        while self.heap:
            entry = self.heap[0]
            cell = entry[3]
            if self.open_set.get(cell) == (entry[0], entry[1], entry[2]):
                return (entry[0], entry[1])
            heappop(self.heap)
        return (float("inf"), float("inf"))

    def _extract_path(self) -> list[GridCell] | None:
        if self.rhs.get(self.start, float("inf")) == float("inf"):
            return None

        path = [self.start]
        current = self.start
        visited = {current}

        while current != self.goal:
            candidates = [
                (
                    self.grid.edge_cost(current, neighbor)
                    + self.g.get(neighbor, float("inf")),
                    neighbor,
                )
                for neighbor in self.grid.neighbors(current)
            ]
            feasible = [item for item in candidates if item[0] < float("inf")]
            if not feasible:
                return None

            _, next_cell = min(feasible)
            if next_cell in visited:
                return None
            path.append(next_cell)
            visited.add(next_cell)
            current = next_cell

        return path

    @staticmethod
    def _heuristic(start: GridCell, goal: GridCell) -> float:
        return hypot(start[0] - goal[0], start[1] - goal[1])
