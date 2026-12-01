from collections import Counter
from math import prod
from pathlib import Path

INPUT_FILE = Path(__file__).with_suffix(".input")


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    INPUT = [int(l) for l in DATA.split("\n")]

    SORTED_TOTALS = Counter(INPUT).most_common()
    print(prod(n for n, _ in SORTED_TOTALS[:3]))
    print(prod(n for n, _ in SORTED_TOTALS[-3:]))
