from collections import Counter
from pathlib import Path

INPUT_FILE = Path(__file__).with_suffix(".input")

GROUND = "roygbv"
GROUND_LEN = len(GROUND)


def part1(instructions: str):
    ground_index = 0
    steps = 0
    for c in instructions:
        next_index = GROUND.index(c)
        steps += (next_index - ground_index) % GROUND_LEN or GROUND_LEN
        ground_index = next_index
    return steps


def part2(instructions: str):
    letters = Counter(instructions)
    return part1("".join(c * letters[c] for c in "rvbgyo"))


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    INPUT = DATA.strip()

    print(part1(INPUT))
    print(part2(INPUT))
