from pathlib import Path

INPUT_FILE = Path(__file__).with_suffix(".input")


def solve(desired: str) -> str:
    for sub_length in range(1, len(desired) + 1):
        sub_str = ["?"] * sub_length
        for i, c in enumerate(desired):
            if c == "?":
                continue
            sub_c = sub_str[i % sub_length]
            if sub_c == "?":
                sub_str[i % sub_length] = c
            elif sub_c != c:
                break
        else:
            return "".join(sub_str)
    return ""


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    INPUT = DATA.splitlines()

    print(sum(len(solve(s)) for s in INPUT))
    print(len(solve("".join(INPUT))))
