import numpy as np
from scipy.ndimage import label

from day10 import part_two, get_hash_str, SALT

DATA = "ljoxqyyw"
EXAMPLE_DATA = "flqrgnkx"


def build_array(seed: str) -> list[list[int]]:
    rows = []
    for i in range(128):
        row_seed = [ord(i) for i in (seed + "-" + str(i))] + SALT
        knot_list = [*range(256)]
        part_two(knot_list, row_seed)
        row_str = "".join([f"{int(c, 16):04b}" for c in get_hash_str(knot_list)])
        int_list = [1 if c == "1" else 0 for c in row_str]
        rows.append(int_list)
    return rows


def part_1(disk: list[list[int]]) -> int:
    sum_bits = 0
    for row in disk:
        bin_sum = sum(row)
        print(f"sum {bin_sum} from {''.join(str(i) for i in row)}")
        sum_bits += bin_sum

    return sum_bits


def part_2(disk: list[list[int]]) -> int:
    nparray = np.array(disk)
    print(nparray)
    labeled_array, count = label(nparray)
    print(labeled_array)
    return count


if __name__ == "__main__":
    DISK = build_array(DATA)

    print(part_1(DISK))
    print(part_2(DISK))
