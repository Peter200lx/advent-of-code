from pathlib import Path
from typing import NamedTuple

INPUT_FILE = Path(__file__).with_suffix(".input")

TARGET_NUMBER = 2026


class Condition(NamedTuple):
    dir: str
    val: int


class Instruction(NamedTuple):
    op: str
    val: int
    condition: Condition | None


def part1_evil(instructions: list[str]) -> int:
    # How I initially got the solution, but not leaving live
    acc = TARGET_NUMBER
    for line in instructions:
        if "if" in line:
            line += " else acc"
        acc = eval(line[6:])  # EVIL fast solution
    return acc


def parse_program(lines: list[str]) -> list[Instruction]:
    instructions = []
    for line in lines:
        cond = None
        if " if " in line:
            line, cond_str = line.split(" if ")
            _, dir_str, val_str = cond_str.split(" ")
            cond = Condition(dir_str, int(val_str))

        if " + " in line:
            _, val_str = line.split(" + ")
            instructions.append(Instruction("add", int(val_str), cond))
        else:
            _, _, val_str, *_ = line.split(" ")
            instructions.append(Instruction("sub", int(val_str), cond))
    return instructions


def part1(instructions: list[Instruction]) -> int:
    acc = TARGET_NUMBER
    for inst in instructions:
        changed_val = inst.val - acc if inst.op == "sub" else inst.val + acc
        if inst.condition is None:
            acc = changed_val
        else:
            if inst.condition.dir == "<":
                if acc < inst.condition.val:
                    acc = changed_val
            else:
                if acc > inst.condition.val:
                    acc = changed_val
    return acc


def merge(ranges: list[range]) -> list[range]:
    ranges.sort(key=lambda r: (r.start, r.stop))
    merged = [ranges[0]]
    for cur in ranges[1:]:
        last = merged[-1]
        if cur.start <= last.stop:
            merged[-1] = range(last.start, max(last.stop, cur.stop))
        else:
            merged.append(cur)
    return merged


def part2(instructions: list[Instruction]) -> int:
    ranges: list[range] = [range(TARGET_NUMBER, TARGET_NUMBER + 1)]

    for inst in reversed(instructions):
        new: list[range] = []

        for prev_range in ranges:
            if inst.op == "add":
                transformed = range(prev_range.start - inst.val, prev_range.stop - inst.val)
            else:
                transformed = range(inst.val - prev_range.stop + 1, inst.val - prev_range.start + 1)

            if inst.condition is None:
                new.append(transformed)
            else:
                cond = inst.condition
                if cond.dir == "<":
                    transformed = range(transformed.start, min(transformed.stop, cond.val))
                    prev_range = range(max(prev_range.start, cond.val), prev_range.stop)
                else:
                    transformed = range(max(transformed.start, cond.val + 1), transformed.stop)
                    prev_range = range(prev_range.start, min(prev_range.stop, cond.val + 1))

                if len(transformed) > 0:
                    new.append(transformed)
                if len(prev_range) > 0:
                    new.append(prev_range)

        ranges = merge(new)

    return sum(len(r) for r in ranges)


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    INSTRUCTIONS = [*DATA.splitlines()]

    PARSED = parse_program(INSTRUCTIONS)

    print(part1(PARSED))
    print((part2(PARSED)))
