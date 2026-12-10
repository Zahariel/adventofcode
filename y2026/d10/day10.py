import operator
from functools import reduce
from typing import NamedTuple, Optional

from breadth_first import breadth_first, a_star
from coord_utils import Coord2D, ORTHO_DIRS
from parsing import split_on_blank


class Region(NamedTuple):
    walls: set[Coord2D]
    starts: frozenset[Coord2D]
    shelters: set[Coord2D]
    height: int
    width: int
    distance_from_shelter: dict[Coord2D, int]

def convert_region(raw_region):
    walls = set()
    starts = set()
    shelters = set()

    for y, line in enumerate(raw_region):
        for x, char in enumerate(line):
            if char == "@":
                starts.add(Coord2D(x, y))
            elif char == "S":
                shelters.add(Coord2D(x, y))
            elif char == "#":
                walls.add(Coord2D(x, y))
    return Region(walls, frozenset(starts), shelters, len(raw_region), len(raw_region[0]), dict())

with open("input.txt") as f:
    raw_regions = split_on_blank(f)
    regions = [convert_region(r) for r in raw_regions]


def solve(region):

    # each region is several separate chambers with one robot each
    def neighbors(coord):
        for nbr in coord.ortho_neighbors():
            if nbr not in region.walls:
                yield (1, nbr)

    # we're deliberately doing this backwards because it doesn't matter for part 1 and helps out part 2
    exit_reached = None
    def process(dist: int, coord: Coord2D):
        # we only call process the first time we reach a node
        region.distance_from_shelter[coord] = dist
        if coord in region.starts:
            # don't exit early because we need distance_from_shelter complete
            nonlocal exit_reached
            exit_reached = coord

    total_moves = 0
    for robot in region.shelters:
        breadth_first(robot, neighbors, process)
        assert exit_reached is not None
        # intellij says this is unreachable but it isn't because it doesn't know that exit_reached will change
        total_moves += region.distance_from_shelter[exit_reached]
        exit_reached = None

    return total_moves

print(reduce(operator.mul, [solve(r) for r in regions]))



# part 2: hmmm.

def solve2(region) -> Optional[int]:

    def neighbors(state: frozenset[Coord2D]):
        for dir in ORTHO_DIRS:
            new_state = set()
            for robot in state:
                if robot + dir in region.walls:
                    new_state.add(robot)
                else:
                    new_state.add(robot + dir)
            # this has to be scaled up by the number of robots so that the estimator is admissible
            yield len(region.starts), frozenset(new_state)

    def process(_, dist, state: frozenset[Coord2D]):
        if state <= region.shelters:
            return dist
        else:
            return None

    def estimator(state: frozenset[Coord2D]):
        return sum(region.distance_from_shelter[coord] for coord in state)

    return a_star([region.starts], neighbors, process, estimator_fn=estimator)

total = 1
for i, region in enumerate(regions):
    result = solve2(region)
    assert result is not None
    result //= len(region.starts)
    print(i, result)
    total *= result

print(total)
