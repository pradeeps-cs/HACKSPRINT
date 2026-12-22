from __future__ import annotations

from dataclasses import dataclass, field
from math import sqrt
from typing import Iterable


GridCell = tuple[int, int]


@dataclass
class GridMap:
    width: int
    height: int
    blocked: set[GridCell] = field(default_factory=set)
    terrain_costs: dict[GridCell, float] = field(default_factory=dict)

    def is_valid(self, cell: GridCell) -> bool:
        x, y = cell
        return (
            0 <= x < self.width
            and 0 <= y < self.height
            and cell not in self.blocked
        )

    def neighbors(self, cell: GridCell) -> list[GridCell]:
        return [
            candidate
            for candidate in self.adjacent(cell)
            if self.is_valid(candidate)
        ]

    def adjacent(self, cell: GridCell) -> list[GridCell]:
        x, y = cell
        candidates = [
            (x - 1, y),
            (x + 1, y),
            (x, y - 1),
            (x, y + 1),
            (x - 1, y - 1),
            (x - 1, y + 1),
            (x + 1, y - 1),
            (x + 1, y + 1),
        ]
        neighbors = [
            candidate
            for candidate in candidates
            if 0 <= candidate[0] < self.width
            and 0 <= candidate[1] < self.height
        ]

        if not self.allow_corner_cutting:
            neighbors = [
                candidate
                for candidate in neighbors
                if self._corner_is_clear(cell, candidate)
            ]
        return neighbors

    def _corner_is_clear(self, start: GridCell, goal: GridCell) -> bool:
        dx = goal[0] - start[0]
        dy = goal[1] - start[1]
        if dx == 0 or dy == 0:
            return True
        return self.is_valid((start[0] + dx, start[1])) and self.is_valid(
            (start[0], start[1] + dy)
        )

    @property
    def allow_corner_cutting(self) -> bool:
        return False

    def edge_cost(self, start: GridCell, goal: GridCell) -> float:
        if not self.is_valid(start) or not self.is_valid(goal):
            return float("inf")
        dx = abs(start[0] - goal[0])
        dy = abs(start[1] - goal[1])
        base = sqrt(2.0) if dx + dy == 2 else 1.0
        terrain = self.terrain_costs.get(goal, 0.0)
        return base * (1.0 + max(terrain, 0.0))

    def set_blocked(self, cells: Iterable[GridCell]) -> None:
        self.blocked.update(cell for cell in cells if self.is_valid(cell))

    def set_terrain_cost(
        self,
        cell: GridCell,
        cost: float,
    ) -> None:
        if self.is_valid(cell):
            self.terrain_costs[cell] = max(cost, 0.0)

    @classmethod
    def from_occupancy_data(
        cls,
        width: int,
        height: int,
        data: Iterable[int],
        *,
        blocked_threshold: int = 50,
    ) -> "GridMap":
        values = list(data)
        if len(values) != width * height:
            raise ValueError(
                "Occupancy data length does not match width * height."
            )

        blocked = {
            (index % width, index // width)
            for index, value in enumerate(values)
            if value >= blocked_threshold
        }
        return cls(width=width, height=height, blocked=blocked)
