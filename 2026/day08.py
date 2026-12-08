from pathlib import Path
from math import ceil, sqrt

INPUT_FILE = Path(__file__).with_suffix(".input")

PART_2_ADD = 100_000_000_000_000


def part1(seed: str, start: int, length: int) -> str:
    length_needed = start + length
    line = seed
    for step in range(1, 9999999):
        last_line = line
        line += last_line[step - 1 : step * 2 - 1][::-1]
        if len(line) > length_needed:
            return line[start - 1 : start + length - 1]
    return "how did you get here?"


def get_char_at(seed: str, wanted: int):
    if wanted <= len(seed):
        return seed[wanted - 1]

    # Step that created wanted (quadratic eq of triangular number sum)
    n = ceil((-1 + sqrt(1 + 8 * (wanted - len(seed)))) / 2)

    # String length of step that created wanted
    prev_length = len(seed) + ((n - 1) * n) // 2

    # Position of character before step n
    # (n - 1) + (n - (wanted - prev_length) + 1) = 2n - (wanted - prev_length)
    prev_wanted = 2 * n - (wanted - prev_length)

    return get_char_at(seed, prev_wanted)


def part2(seed: str, start: int, length: int) -> str:
    new_start = start + PART_2_ADD
    return "".join(get_char_at(seed, new_start + i) for i in range(length))


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    SEED, START, LENGTH = (line.split(": ")[1] for line in DATA.splitlines())

    print(part1(SEED, int(START), int(LENGTH)))
    print(part2(SEED, int(START), int(LENGTH)))
