from pathlib import Path
from typing import NamedTuple

import numpy as np

INPUT_FILE = Path(__file__).with_suffix(".input")


class Equation(NamedTuple):
    coefficients: list[tuple[str, int]]
    constant: int


def parse_and_solve(lines: list[str]) -> dict[str, tuple[int, int]]:
    location_names: set[str] = set()
    x_eqs: list[Equation] = []
    y_eqs: list[Equation] = []

    for line in lines:
        name, _is, *parts = line.split()
        location_names.add(name)

        if parts[0] == "at":
            x, y = parts[1].split(",")
            x_eqs.append(Equation([(name, 1)], int(x)))
            y_eqs.append(Equation([(name, 1)], int(y)))
        elif parts[1] == "from":
            dx, dy = parts[0].split(",")
            location_names.add(parts[2])
            x_eqs.append(Equation([(name, 1), (parts[2], -1)], int(dx)))
            y_eqs.append(Equation([(name, 1), (parts[2], -1)], int(dy)))
        elif parts[0] == "between":
            first, second = parts[1], parts[3]
            location_names.add(first)
            location_names.add(second)
            x_eqs.append(Equation([(name, 2), (first, -1), (second, -1)], 0))
            y_eqs.append(Equation([(name, 2), (first, -1), (second, -1)], 0))

    name_index = {name: i for i, name in enumerate(location_names)}
    num_locs = len(location_names)

    def build_and_solve(eqs: list[Equation]) -> np.ndarray:
        num_eq = len(eqs)
        A = np.zeros((num_eq, num_locs), dtype=np.float64)
        b = np.zeros(num_eq, dtype=np.float64)
        for i, row in enumerate(eqs):
            for name, coeff in row.coefficients:
                A[i, name_index[name]] = coeff
            b[i] = row.constant
        solution, *_ = np.linalg.lstsq(A, b, rcond=None)
        return solution

    x_coords = build_and_solve(x_eqs)
    y_coords = build_and_solve(y_eqs)

    return {
        name: (int(round(x_coords[i])), int(round(y_coords[i])))
        for name, i in name_index.items()
    }


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    LOC_LINES = list(DATA.splitlines())

    solution = parse_and_solve(LOC_LINES)

    print(f"{solution['SHOVEL'][0]},{solution['SHOVEL'][1]}")
    print(f"{solution['X'][0]},{solution['X'][1]}")
