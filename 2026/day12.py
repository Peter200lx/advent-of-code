import heapq
from collections import deque
from pathlib import Path
from typing import NamedTuple

INPUT_FILE = Path(__file__).with_suffix(".input")

RECURSION_DEPTH = 8


class Coord(NamedTuple):
    x: int
    y: int

    def __add__(self, other: "Coord"):
        return Coord(self.x + other.x, self.y + other.y)

    def __mul__(self, other: int):
        return Coord(self.x * other, self.y * other)


ADJACENT_LOCS = {
    "U": Coord(0, -1),
    "D": Coord(0, 1),
    "L": Coord(-1, 0),
    "R": Coord(1, 0),
}


def fmt_grid(grid: dict[Coord, str]) -> str:
    maxn = max(c.x for c in grid)  # all square
    return "\n".join(
        "".join(grid.get((x, y), " ") for x in range(maxn + 1)) for y in range(maxn + 1)
    )


def edge_map(grid: set[Coord]):
    maxn = max(c.x for c in grid)  # all square
    edge_connections: dict[str, dict[str, int]] = {}
    edges_locs = {
        "U": Coord(maxn // 2, 0),
        "D": Coord(maxn // 2, maxn),
        "L": Coord(0, maxn // 2),
        "R": Coord(maxn, maxn // 2),
    }
    for c, start_loc in edges_locs.items():
        from_edge = edge_connections.setdefault(c, {})
        cost = {start_loc: 0}
        queue = deque([start_loc])
        while queue:
            cur_loc = queue.popleft()
            next_cost = cost[cur_loc] + 1
            for adj_dir in ADJACENT_LOCS.values():
                new_loc = cur_loc + adj_dir
                if new_loc in grid and new_loc not in cost:
                    cost[new_loc] = next_cost
                    queue.append(new_loc)
        for o_c, other_loc in edges_locs.items():
            if other_loc != start_loc and other_loc in cost:
                from_edge[o_c] = cost[other_loc]
    return edge_connections


class Room:
    def __init__(self, name: str, recur: dict[Coord, str], field: set[Coord]):
        self.name = name
        self.recur = recur
        self.grid_size = max(c.x for c in recur) + 1  # Rooms are square
        self.edge_costs = edge_map(field)
        self.all_rooms = {}
        self.depth_cache = {-1: self.edge_costs}

    def add_all(self, all_rooms: dict[str, "Room"]):
        self.all_rooms = all_rooms

    @classmethod
    def from_text(cls, lines: str):
        name_str, recur_str, room_str = lines.split("\n\n")
        _, name, _ = name_str.split('"')
        recursive = {
            Coord(x, y): c
            for y, line in enumerate(recur_str.splitlines())
            for x, c in enumerate(line)
        }
        field = {
            Coord(x, y)
            for y, line in enumerate(room_str.splitlines())
            for x, c in enumerate(line)
            if c == "."
        }
        return cls(name, recursive, field)

    def recurse(self, depth: int) -> dict[str, dict[str, int]]:
        if depth in self.depth_cache:
            return self.depth_cache[depth]

        child_dists = {
            coord: self.all_rooms[room_name].recurse(depth - 1)
            for coord, room_name in self.recur.items()
        }

        result: dict[str, dict[str, int]] = {side: {} for side in "UDLR"}
        edge_to_loc = {
            "U": lambda n: Coord(n, 0),
            "D": lambda n: Coord(n, self.grid_size - 1),
            "L": lambda n: Coord(0, n),
            "R": lambda n: Coord(self.grid_size - 1, n),
        }

        for start_side in "UDLR":
            cost: dict[tuple[Coord, str], int] = {}
            queue: list[tuple[int, Coord, str]] = []

            for i in range(self.grid_size):
                loc = edge_to_loc[start_side](i)
                cost[(loc, start_side)] = 0
                heapq.heappush(queue, (0, loc, start_side))

            while queue:
                dist, loc, dir_from = heapq.heappop(queue)

                # Rotation cost at location
                for out_dir, out_cost in child_dists[loc].get(dir_from, {}).items():
                    next_rotation = (loc, out_dir)
                    new_dist = dist + out_cost
                    if new_dist < cost.get(next_rotation, 9e99):
                        cost[next_rotation] = new_dist
                        heapq.heappush(queue, (new_dist, *next_rotation))

                # Movement cost between locations
                next_move = None
                if dir_from == "R" and loc.x + 1 < self.grid_size:
                    next_move = (Coord(loc.x + 1, loc.y), "L")
                elif dir_from == "L" and loc.x - 1 >= 0:
                    next_move = (Coord(loc.x - 1, loc.y), "R")
                elif dir_from == "D" and loc.y + 1 < self.grid_size:
                    next_move = (Coord(loc.x, loc.y + 1), "U")
                elif dir_from == "U" and loc.y - 1 >= 0:
                    next_move = (Coord(loc.x, loc.y - 1), "D")
                if next_move is not None:
                    new_dist = dist + 1
                    if new_dist < cost.get(next_move, 9e99):
                        cost[next_move] = new_dist
                        heapq.heappush(queue, (new_dist, *next_move))

            for end_side in "UDLR":
                if start_side == end_side:
                    continue
                min_cost = min(
                    cost.get((edge_to_loc[end_side](i), end_side), 9e99)
                    for i in range(self.grid_size)
                )
                result[start_side][end_side] = min_cost

        self.depth_cache[depth] = result
        return result


def part1(rooms: dict[str, Room]) -> int:
    root = rooms["T"]
    final_matrix = root.recurse(RECURSION_DEPTH)

    return final_matrix["L"]["R"]


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    ROOMS_LIST = [Room.from_text(chunk) for chunk in DATA.split("\n\n\n")]
    ROOMS_DICT = {r.name: r for r in ROOMS_LIST}
    [r.add_all(ROOMS_DICT) for r in ROOMS_LIST]

    print(part1(ROOMS_DICT))
