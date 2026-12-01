from collections import Counter
from pathlib import Path

INPUT_FILE = Path(__file__).with_suffix(".input")


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    INPUT = [int(l) for l in DATA.split("\n")]

    totals = Counter(INPUT)
    (a, _), (b, _), (c, _) = totals.most_common(3)
    print(a*b*c)

    (a, _), (b, _), (c, _) = totals.most_common()[-3:]
    print(a*b*c)
