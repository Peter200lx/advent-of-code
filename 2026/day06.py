from pathlib import Path
from typing import NamedTuple

INPUT_FILE = Path(__file__).with_suffix(".input")


class Light:
    def __init__(self, line: str):
        my_id, others = line.split("-")
        self.id = int(my_id)
        self.others_ids = {int(n) for n in others.split(",")} if others else set()

        self.others: set[Light] = set()

    def __repr__(self) -> str:
        if self.others:
            return f"Light({self.id}, {[o.id for o in self.others]})"
        else:
            return f"Light({self.id}, {[o for o in self.others_ids]})"


def build_connections(lines: list[str]):
    lights = {l.id: l for l in [Light(line) for line in lines]}
    for light in list(lights.values()):
        for other_id in light.others_ids:
            if other_id not in lights:
                lights[other_id] = Light(f"{other_id}-")
    for light in lights.values():
        light.others |= {lights[o] for o in light.others_ids}
        for other in light.others:
            other.others.add(light)
    return lights


def depth_paint(light: Light, painted: dict[int, int], depth=0):
    depth += 1
    for other in light.others:
        other_depth = painted.get(other.id, 99e9)
        if depth < other_depth:
            painted[other.id] = depth
            depth_paint(other, painted, depth)


def part1(lights: dict[int, Light]) -> int:
    corners = [l for l in lights.values() if len(l.others) == 2]
    painted = {l.id: 0 for l in corners}
    for corner in corners:
        depth_paint(corner, painted)
    max_depth = max(painted.values())
    return next(l_id for l_id, depth in painted.items() if depth == max_depth)


class Coord(NamedTuple):
    x: int
    y: int

    def __add__(self, other: "Coord"):
        return Coord(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Coord"):
        return Coord(self.x - other.x, self.y - other.y)


def make_arb_coords(first_corner: Light, first_paint: dict[int, int], adj_paint: dict[int, int]):
    visited = {first_corner.id: Coord(0, 0)}
    to_visit = {o.id: (first_corner, o) for o in first_corner.others}
    while to_visit:
        to_id, (from_light, to_light) = to_visit.popitem()
        from_fp, from_ap = first_paint[from_light.id], adj_paint[from_light.id]
        to_fp, to_ap = first_paint[to_light.id], adj_paint[to_light.id]
        dir_fp, dir_ap = to_fp - from_fp, to_ap - from_ap
        if dir_ap == dir_fp:
            next_coord = Coord(1, 0) if dir_ap > 0 else Coord(-1, 0)
        else:
            next_coord = Coord(0, 1) if dir_ap > 0 else Coord(0, -1)
        visited[to_id] = visited[from_light.id] + next_coord
        for new_light in to_light.others:
            if new_light.id in visited or new_light.id in to_visit:
                continue
            to_visit[new_light.id] = (to_light, new_light)
    return visited


PART_2_KNOWN = {1: Coord(47, 30), 2: Coord(29, 59), 3: Coord(56, 35)}
PART_2_TARGET = 2026

TRANSFORMS = [
    lambda c: Coord(c.x, c.y),
    lambda c: Coord(c.x, -c.y),
    lambda c: Coord(-c.x, c.y),
    lambda c: Coord(-c.x, -c.y),
    lambda c: Coord(c.y, c.x),
    lambda c: Coord(c.y, -c.x),
    lambda c: Coord(-c.y, c.x),
    lambda c: Coord(-c.y, -c.x),
]


def part2(lights: dict[int, Light]) -> str:
    corners = [l for l in lights.values() if len(l.others) == 2]

    first_corner = corners[0]
    painted_first = {first_corner.id: 0}
    depth_paint(first_corner, painted_first)

    far_corner_depth = max(painted_first[l.id] for l in corners)
    far_corner = next(l for l in corners if painted_first[l.id] == far_corner_depth)
    adjacent_corner = next(c for c in corners if c.id not in {first_corner.id, far_corner.id})
    painted_second = {adjacent_corner.id: 0}
    depth_paint(adjacent_corner, painted_second)

    arb_coords = make_arb_coords(first_corner, painted_first, painted_second)

    target_coord = arb_coords[PART_2_TARGET]
    known_locs = PART_2_KNOWN
    known_keys = list(sorted(known_locs.keys()))
    known_locs_arb = {k: arb_coords[k] for k in known_keys}

    for transf in TRANSFORMS:
        first_known = known_keys[0]
        offset = known_locs[first_known] - transf(known_locs_arb[first_known])
        if all(known_locs[k] == offset + transf(known_locs_arb[k]) for k in known_keys[1:]):
            final_coord = transf(target_coord) + offset
            return f"{final_coord.x},{final_coord.y}"

    return "NOT FOUND"


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    LIGHT_LINES = list(DATA.splitlines())

    LIGHTS = build_connections(LIGHT_LINES)
    print(part1(LIGHTS))
    print(part2(LIGHTS))
