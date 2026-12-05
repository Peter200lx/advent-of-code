from pathlib import Path

INPUT_FILE = Path(__file__).with_suffix(".input")


class Calc:
    def __init__(self, button_str: str):
        self.buttons = []
        for section in button_str.split():
            section = section.strip("[]")
            if section.startswith("*"):
                self.buttons.append(("op_mul", int(section[1:])))
            elif section.startswith("/"):
                self.buttons.append(("op_div", int(section[1:])))
            elif "->" in section:
                first, second = section.split("->")
                self.buttons.append(("op_conv", int(first), int(second)))
            elif section == "oct":
                self.buttons.append(("op_oct",))
            elif section == "bksp":
                self.buttons.append(("op_bksp",))
            else:
                self.buttons.append(("op_app", int(section)))
        self.p1_cache = {}

    def part1(self, value=0, depth=0):
        if depth > 3:
            return
        this_depth = self.p1_cache.setdefault(depth, set())
        if value in this_depth:
            return
        this_depth.add(value)
        for operation, *params in self.buttons:
            new_value = getattr(self, operation)(value, *params)
            self.part1(new_value, depth + 1)

    def part2(self):
        seen = set()
        values = {0}
        while values:
            val = values.pop()
            if val in seen:
                continue
            seen.add(val)
            for operation, *params in self.buttons:
                new_value = getattr(self, operation)(val, *params)
                if len(f"{new_value}") > 4:
                    new_value = val
                if new_value not in seen:
                    values.add(new_value)
        return sum(seen)

    @staticmethod
    def op_app(value: int, n: int) -> int:
        return int(f"{value}" + f"{n}")

    @staticmethod
    def op_mul(value: int, n: int) -> int:
        return value * n

    @staticmethod
    def op_div(value: int, n: int) -> int:
        return value // n

    @staticmethod
    def op_conv(value: int, first: int, second: int) -> int:
        return int(f"{value}".replace(str(first), str(second)))

    @staticmethod
    def op_oct(value: int):
        return int(oct(value)[2:])

    @staticmethod
    def op_bksp(value: int):
        return int(f"{value}"[:-1] or 0)


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    BUTTON_STR = DATA

    CALC = Calc(BUTTON_STR)
    CALC.part1()
    print(sum(CALC.p1_cache[3]))
    print(CALC.part2())
