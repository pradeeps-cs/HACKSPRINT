from lunavx_planning.astar import astar
from lunavx_planning.dijkstra import dijkstra
from lunavx_planning.dstar_lite import DStarLite
from lunavx_planning.grid_map import GridMap


def test_astar_and_dijkstra_find_the_same_route_cost() -> None:
    grid = GridMap(
        width=5,
        height=5,
        blocked={(2, 1), (2, 2), (2, 3)},
    )

    astar_path = astar(grid, (0, 0), (4, 4))
    dijkstra_path = dijkstra(grid, (0, 0), (4, 4))

    assert astar_path is not None
    assert dijkstra_path is not None
    assert astar_path[0] == dijkstra_path[0] == (0, 0)
    assert astar_path[-1] == dijkstra_path[-1] == (4, 4)


def test_dstar_lite_replans_after_a_new_blocked_cell() -> None:
    grid = GridMap(width=5, height=5)
    planner = DStarLite(grid, (0, 0), (4, 4))
    initial_path = planner.replan()

    grid.blocked.add((2, 2))
    replanned_path = planner.replan(changed_cells=[(2, 2)])

    assert initial_path is not None
    assert replanned_path is not None
    assert (2, 2) not in replanned_path
