from collections import deque
from math import prod
from pathlib import Path
from typing import NamedTuple
import heapq

INPUT_FILE = Path(__file__).with_suffix(".input")


class Coord(NamedTuple):
    x: int
    y: int

    def __add__(self, other: "Coord"):
        return Coord(self.x + other.x, self.y + other.y)


ADJACENT_LOCS = [Coord(0, 1), Coord(1, 0), Coord(0, -1), Coord(-1, 0)]


def print_maze(maze: dict[Coord, str]):
    maxx = max(c.x for c in maze)
    maxy = max(c.y for c in maze)
    for y in range(maxy + 1):
        print("".join(maze.get((x, y), " ") for x in range(maxx + 1)))


def flood(maze: dict[Coord, str], start_loc: Coord) -> dict[Coord, int]:
    possible_field: dict[Coord, int] = {start_loc: 0}
    to_check = deque([(0, start_loc)])
    while to_check:
        cost, from_loc = to_check.popleft()
        new_cost = cost + 1
        for dir in ADJACENT_LOCS:
            move_loc = from_loc + dir
            if move_loc in maze and move_loc not in possible_field:
                possible_field[move_loc] = new_cost
                to_check.append((new_cost, move_loc))
    return possible_field


def part1(maze: dict[Coord, str]) -> int:
    all_shelters = [l for l, c in maze.items() if c == "S"]
    all_robots = [l for l, c in maze.items() if c == "@"]
    all_shelter_paths = [flood(maze, l) for l in all_shelters]
    return sum(path.get(r, 0) for path in all_shelter_paths for r in all_robots)


def part2(maze: dict[Coord, str]) -> int:
    all_shelters = [l for l, c in maze.items() if c == "S"]
    all_robots = [l for l, c in maze.items() if c == "@"]
    all_shelter_paths = [flood(maze, l) for l in all_shelters]
    ordered_shelter_paths = [next(d for d in all_shelter_paths if r in d) for r in all_robots]
    goal_state = tuple(next(s for s in all_shelters if s in d) for d in ordered_shelter_paths)

    def heuristic(robots: tuple[Coord, ...]) -> int:
        return max(ordered_shelter_paths[i][r_l] for i, r_l in enumerate(robots))

    start = tuple(all_robots)
    state_values = {start: 0}
    moves_to_check = [(heuristic(start), start)]
    while moves_to_check:
        _, state = heapq.heappop(moves_to_check)
        cost = state_values[state]
        if state == goal_state:
            return cost
        for dir in ADJACENT_LOCS:
            new_r = tuple(n_l if (n_l := l + dir) in maze else l for l in state)
            new_cost = cost + 1
            if new_cost < state_values.get(new_r, 9e999):
                state_values[new_r] = new_cost
                heapq.heappush(moves_to_check, (new_cost + heuristic(new_r), new_r))
    raise Exception("No solution found")


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    MAZE_STRINGS = DATA.split("\n\n")
    MAZES = [
        {
            Coord(x, y): c
            for y, line in enumerate(m.split("\n"))
            for x, c in enumerate(line)
            if c != "#"
        }
        for m in MAZE_STRINGS
    ]

    # for MAZE in MAZES:
    #     print_maze(MAZE)
    print(prod(part1(m) for m in MAZES))
    print(prod(part2(m) for m in MAZES))
