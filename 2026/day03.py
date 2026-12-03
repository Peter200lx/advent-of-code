from pathlib import Path
from typing import NamedTuple

INPUT_FILE = Path(__file__).with_suffix(".input")


class Coord(NamedTuple):
    x: int
    y: int


def square(field: set[Coord]) -> int:
    maxx = max(c.x for c in field)
    count = 0
    for loc in field:
        for x in range(loc.x + 1, maxx + 1):
            if (x, loc.y) in field:
                delta = x - loc.x
                if (x, loc.y + delta) in field and (loc.x, loc.y + delta) in field:
                    count += 1
    return count


def rotated(field: set[Coord]) -> int:
    maxx = max(c.x for c in field)
    maxy = max(c.y for c in field)
    count = 0
    for loc in field:
        for x in range(loc.x + 1, maxx + 1):
            for y in range(loc.y + 1, maxy + 1):
                if (x, y) in field:
                    delta_x = x - loc.x
                    delta_y = y - loc.y
                    if (loc.x - delta_y, loc.y + delta_x) in field and (
                        x - delta_y,
                        y + delta_x,
                    ) in field:
                        count += 1
    return count


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    FIELD = {
        Coord(x, y)
        for y, line in enumerate(DATA.split("\n"))
        for x, c in enumerate(line)
        if c == "#"
    }

    print(square(FIELD))
    print(square(FIELD) + rotated(FIELD))
