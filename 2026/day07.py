from pathlib import Path
from typing import NamedTuple

INPUT_FILE = Path(__file__).with_suffix(".input")


class Coord(NamedTuple):
    x: int
    y: int

    def __add__(self, other: "Coord"):
        return Coord(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Coord"):
        return Coord(self.x - other.x, self.y - other.y)

    def mid_point(self, other: "Coord"):
        return Coord((self.x + other.x) // 2, (self.y + other.y) // 2)

    def mirror(self, other: "Coord"):
        return self + (self - other)

    def __str__(self) -> str:
        return f"{self.x},{self.y}"


class Location:
    def __init__(self, line: str):
        my_id, _is, *rest = line.split()
        self.id = my_id
        self.loc: Coord | None = None
        self.rel: dict[str, Coord] = {}
        self.btwn: tuple[str, str] | None = None
        if rest[0] == "at":
            x, y = rest[-1].split(",")
            self.loc = Coord(int(x), int(y))
        elif rest[1] == "from":
            x, y = rest[0].split(",")
            self.rel[rest[-1]] = Coord(int(x), int(y))
        elif rest[0] == "between":
            self.btwn = (rest[1], rest[-1])
        self.refs: dict[str, Location] = {}
        self.unknown_refs: dict[str, set[str]] = {}

    def add_unknown_refs(self):
        """Add unknown refs to shared dict, both refs and unknown_refs must be set first"""
        for other_id in self.rel:  # Only 1 item
            if other_id not in self.refs:
                other_set = self.unknown_refs.setdefault(other_id, set())
                other_set.add(self.id)
        if self.btwn:
            for other_id in self.btwn:
                if other_id not in self.refs:
                    other_set = self.unknown_refs.setdefault(other_id, set())
                    other_set.add(self.id)

    def my_loc(self) -> Coord | None:
        if self.loc:
            return self.loc
        if self.rel:
            for other_id, rel_coord in self.rel.items():  # only 1 item
                other_loc = self.refs[other_id].my_loc()
                self.loc = other_loc + rel_coord
                return self.loc
        if self.btwn:
            first_loc, sec_loc = (self.refs[n].my_loc() for n in self.btwn)
            self.loc = first_loc.mid_point(sec_loc)
            return self.loc

    # def find_unknown_loc(self, to_find: str, from_loc: str|None = None) -> Coord:
    #     # NOT WORKING DEAD CODE
    #     loc_set = self.unknown_refs.get(to_find)
    #     assert loc_set, f"There has to be a reference backwards {to_find=} {from_loc=}"
    #     if from_loc:
    #         loc_set -= {from_loc}
    #     assert len(loc_set) == 1, f"I'm assuming only one backref {to_find=} {loc_set}"
    #     ref_loc_name = loc_set.pop()
    #     print(f"{ref_loc_name=}")
    #     if ref_loc_name in self.refs:
    #         other_loc = self.refs[ref_loc_name]
    #     elif ref_loc_name in self.unknown_refs:
    #         self.find_unknown_loc(ref_loc_name)
    #         other_loc = self.refs[ref_loc_name]
    #     else:
    #         raise Exception("Unknown unknown location")
    #     other_coord = other_loc.my_loc()
    #     if other_loc.rel:
    #         for find_name, rel_coord in other_loc.rel.items():  # only 1 item
    #             assert find_name == to_find, "what are we even doing here"
    #             find_coord = other_coord - rel_coord
    #             self.refs[to_find] = Location(f"{to_find} is at {find_coord}")
    #             return find_coord
    #     elif other_loc.btwn:
    #         third_loc_name = next(s for s in other_loc.btwn if s != to_find)
    #         if third_loc_name not in self.refs:
    #             assert third_loc_name in self.unknown_refs
    #             self.find_unknown_loc(third_loc_name)
    #         third_coord = self.refs[third_loc_name].my_loc()
    #         find_coord = other_coord.mirror(third_coord)
    #         self.refs[to_find] = Location(f"{to_find} is at {find_coord}")
    #         return find_coord
    #     else:
    #         raise Exception("Unknown reference type")

    def crunch_rules_until(self, to_find: str) -> Coord:
        print(f"{len(self.refs)=}")
        known_coords: dict[str, Coord] = {l.id: l.loc for l in self.refs.values() if l.loc}
        unsatisfied_locs = [l for l in self.refs.values() if l.loc is None]
        print(f"{len(known_coords)=} {len(unsatisfied_locs)=}")
        while to_find not in known_coords:
            satisfied_locs = []
            for location in unsatisfied_locs:
                if location.rel:
                    for other_name, rel_coord in location.rel.items():  # only 1 item
                        if location.id not in known_coords and other_name in known_coords:
                            known_coords[location.id] = known_coords[other_name] + rel_coord
                            satisfied_locs.append(location)
                        if location.id in known_coords and other_name not in known_coords:
                            known_coords[other_name] = known_coords[location.id] - rel_coord
                            satisfied_locs.append(location)
                if location.btwn:
                    target, ref1, ref2 = location.id, *location.btwn
                    if ref1 in known_coords and ref2 in known_coords and target not in known_coords:
                        known_coords[target] = known_coords[ref1].mid_point(known_coords[ref2])
                        satisfied_locs.append(location)
                    elif (
                        target in known_coords and ref1 in known_coords and ref2 not in known_coords
                    ):
                        known_coords[ref2] = known_coords[target].mirror(known_coords[ref1])
                        satisfied_locs.append(location)
                    elif (
                        target in known_coords and ref2 in known_coords and ref1 not in known_coords
                    ):
                        known_coords[ref1] = known_coords[target].mirror(known_coords[ref2])
                        satisfied_locs.append(location)
            for loc in satisfied_locs:
                unsatisfied_locs.remove(loc)
            if len(satisfied_locs) == 0:
                print(f"{len(known_coords)=} {len(unsatisfied_locs)=}")
                raise Exception
        return known_coords[to_find]


def build_connections(lines: list[str]):
    all_locs = {}
    unknown_locs = {}
    for line in lines:
        loc = Location(line)
        loc.refs = all_locs
        loc.unknown_refs = unknown_locs
        loc.add_unknown_refs()
        all_locs[loc.id] = loc
    return all_locs


if __name__ == "__main__":
    DATA = INPUT_FILE.read_text().strip()
    LOC_LINES = list(DATA.splitlines())

    LOCATIONS = build_connections(LOC_LINES)

    SHOVEL = LOCATIONS["SHOVEL"]
    print(SHOVEL.my_loc())
    # print(SHOVEL.crunch_rules_until("X"))
