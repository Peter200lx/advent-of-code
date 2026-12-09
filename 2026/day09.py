from pathlib import Path
from typing import NamedTuple

INPUT_FILE = Path(__file__).with_suffix(".input")


class Coord(NamedTuple):
    x: int
    y: int

    def __add__(self, other: "Coord"):
        return Coord(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Coord"):
        return Coord(self.x - other.x, self.y - other.y)

    def __neg__(self) -> "Coord":
        return Coord(-self.x, -self.y)


TRACE_VALUES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13, "#": 0, ".": 0}

ADJACENT_LOCS = [Coord(0, 1), Coord(1, 0), Coord(0, -1), Coord(-1, 0)]

TRACE_ADJ = {
    "|": {Coord(0, -1), Coord(0, 1)},
    "-": {Coord(-1, 0), Coord(1, 0)},
    "F": {Coord(1, 0), Coord(0, 1)},
    "7": {Coord(-1, 0), Coord(0, 1)},
    "L": {Coord(0, -1), Coord(1, 0)},
    "J": {Coord(-1, 0), Coord(0, -1)},
}
TRACE_ADJ_FULL = {
    **TRACE_ADJ,
    "#": set(),
    ".": {Coord(1, 0), Coord(-1, 0), Coord(0, 1), Coord(0, -1)},
}
REV_TRACE_ADJ_FULL = {frozenset(v): k for k, v in TRACE_ADJ_FULL.items()}


def print_board(board: dict[Coord, str]):
    maxx = max(c.x for c in board)
    maxy = max(c.y for c in board)
    for y in range(maxy + 1):
        print("".join(board[(x, y)] for x in range(maxx + 1)))


def board_print_cost(board: dict[Coord, str]) -> int:
    return sum(TRACE_VALUES[c] * (1 + l.y + l.x * 1000) for l, c in board.items())


def part1(board: dict[Coord, str]):
    board = board.copy()
    changed = True
    while changed:
        changed = False
        damaged = [l for l, c in board.items() if c == "."]
        for loc in damaged:
            must_connect, cannot_connect = set(), set()

            for delta in ADJACENT_LOCS:
                adj_loc = loc + delta
                val = board.get(adj_loc, "#")

                if val == "#":
                    cannot_connect.add(delta)
                    continue
                elif val == ".":
                    continue
                if -delta in TRACE_ADJ[val]:
                    must_connect.add(delta)
                else:
                    cannot_connect.add(delta)

            possible_shapes = []
            for shape, connections in TRACE_ADJ.items():
                if must_connect.issubset(connections) and connections.isdisjoint(cannot_connect):
                    possible_shapes.append(shape)

            if len(possible_shapes) == 1:
                board[loc] = possible_shapes[0]
                changed = True
    return board


def part2(board: dict[Coord, str]):
    # Logic for part 2 adapted from this reddit solution
    # https://www.reddit.com/r/adventofcode/comments/1yghwul/comment/19tv9a4ejaow4/
    possibilities = {pos: TRACE_ADJ_FULL[char] for pos, char in board.items()}

    changed = True
    while changed:
        changed = False
        for loc, dir_set in possibilities.items():
            if len(dir_set) <= 2:  # Determined or obstruction location
                continue

            candidate_dirs = {d for d in dir_set if -d in possibilities.get(loc + d, set())}
            fixed_dirs = {d for d in candidate_dirs if len(possibilities.get(loc + d, set())) == 2}

            if len(fixed_dirs) == 2:  # Part 1 forced shape logic
                candidate_dirs = fixed_dirs
            elif len(fixed_dirs) == 1 and len(candidate_dirs) > 2:
                # Part 2 single-loop constraint: Walk the chain of fixed tiles (follow
                # the known trace) to the other end. If it ends adjacent to loc then we
                # know we would have a small loop and can discard the direction that
                # would close the loop.
                prev_loc = loc
                head_loc = loc + next(iter(fixed_dirs))
                while len(possibilities.get(head_loc, set())) == 2:
                    next_dir = (possibilities[head_loc] - {prev_loc - head_loc}).pop()
                    prev_loc = head_loc
                    head_loc = head_loc + next_dir
                # No-op if head_loc is not adjacent to loc aka not one of ADJACENT_LOCS
                candidate_dirs.discard(head_loc - loc)

            if candidate_dirs != possibilities[loc]:
                possibilities[loc] = candidate_dirs
                changed = True

    return {pos: REV_TRACE_ADJ_FULL[frozenset(ds)] for pos, ds in possibilities.items()}


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    BOARD = {Coord(x, y): c for y, line in enumerate(DATA.split("\n")) for x, c in enumerate(line)}

    # print_board(BOARD)
    # print(board_print_cost(BOARD))
    BOARD_P1 = part1(BOARD)
    # print_board(BOARD_P1)
    print(board_print_cost(BOARD_P1))
    BOARD_P2 = part2(BOARD_P1)
    # print_board(BOARD_P2)
    print(board_print_cost(BOARD_P2))
