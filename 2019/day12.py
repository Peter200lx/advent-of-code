from math import gcd
import re
from functools import reduce

DATA = """
<x=13, y=-13, z=-2>
<x=16, y=2, z=-15>
<x=7, y=-18, z=-12>
<x=-3, y=-8, z=-8>""".strip()

RE_NUMS = re.compile(r"-?\d+")


def new_velocity(locations: list[int], velocities: list[int]):
    for i, first in enumerate(locations):
        for j, second in enumerate(locations):
            if i == j:
                continue
            if first > second:
                velocities[i] += -1
            elif first < second:
                velocities[i] += 1


def new_locations(locations: list[int], velocities: list[int]):
    for i, v in enumerate(velocities):
        locations[i] += v


def axis_period(
    starting_locations: list[int], stop_count: int | None = None
) -> int | tuple[list[int], list[int]]:
    locations = starting_locations[:]
    starting_velocities = [0] * len(locations)
    velocities = starting_velocities[:]
    count = 0
    while True:
        new_velocity(locations, velocities)
        new_locations(locations, velocities)
        count += 1
        if count == stop_count:
            return locations, velocities
        if locations == starting_locations and velocities == starting_velocities:
            return count


def part1(moons: list[tuple[int, ...]], cycles: int = 1000) -> int:
    results = [axis_period([m[i] for m in moons], cycles) for i in range(len(moons[0]))]
    multi_dimensional_locations, multi_dimensional_velocities = zip(*results)
    lsum = [sum(abs(n) for n in c) for c in zip(*multi_dimensional_locations)]
    vsum = [sum(abs(n) for n in c) for c in zip(*multi_dimensional_velocities)]
    energy_per_moon = [cl * cv for cl, cv in zip(lsum, vsum)]
    return sum(energy_per_moon)


def part2(moons: list[tuple[int, ...]]) -> int:
    periods = [axis_period([m[i] for m in moons]) for i in range(len(moons[0]))]
    # Calculate the LCM as suggested by https://stackoverflow.com/a/55773512/1038644
    return reduce(lambda a, b: a * b // gcd(a, b), periods)


if __name__ == "__main__":
    starting_moons = [
        tuple(map(int, RE_NUMS.findall(line))) for line in DATA.split("\n")
    ]
    print(part1(starting_moons))
    print(part2(starting_moons))
