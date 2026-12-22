import argparse

from .astar import astar
from .dijkstra import dijkstra
from .grid_map import GridMap


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a LunaNav-X planning algorithm on a grid."
    )
    parser.add_argument("--width", type=int, default=20)
    parser.add_argument("--height", type=int, default=20)
    parser.add_argument("--start", default="0,0")
    parser.add_argument("--goal", default="19,19")
    parser.add_argument("--blocked", default="")
    parser.add_argument(
        "--algorithm",
        choices=("astar", "dijkstra"),
        default="astar",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    blocked = {
        tuple(int(value) for value in item.split(":"))
        for item in args.blocked.split(",")
        if item
    }
    grid = GridMap(args.width, args.height, blocked=blocked)
    start = tuple(int(value) for value in args.start.split(","))
    goal = tuple(int(value) for value in args.goal.split(","))

    if args.algorithm == "astar":
        path = astar(grid, start, goal)
    else:
        path = dijkstra(grid, start, goal)

    if path is None:
        print("No feasible route.")
        return
    print(" -> ".join(f"({x},{y})" for x, y in path))


if __name__ == "__main__":
    main()
