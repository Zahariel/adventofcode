from parsy import string, any_char

from breadth_first import breadth_first
from coord_utils import ORTHO_DIRS, Coord2D
from parsing import split_on_double_blank, split_on_blank

FILE_NAME = "input.txt"
SHOULD_CHECK_MUNDANES = True

# FILE_NAME = "test.txt"
# SHOULD_CHECK_MUNDANES = False

def parse_room(lines):
    [title], recursive, mundane = tuple(split_on_blank(lines))
    title_parser = string("Room \"") >> any_char << string("\":")
    return title_parser.parse(title), recursive, mundane

with open(FILE_NAME) as f:
    raw_rooms = split_on_double_blank(f)
    parsed_rooms = [parse_room(room) for room in raw_rooms]
    rooms = {name: (rec, mun) for name, rec, mun in parsed_rooms}

# step 1: find shortest paths through each mundane tile from entry square to stepping
# off of exit square. all mundane rooms only enter and exit at the center

def get_mundane_costs(mundane):
    # entry dir -> exit dir -> cost
    results = {entry: dict() for entry in ORTHO_DIRS}

    entry_squares = {
        (-dir + Coord2D(1, 1)) * ((len(mundane) - 1) // 2) : dir for dir in ORTHO_DIRS
    }

    def neighbors(coord):
        for nbr in coord.ortho_neighbors():
            if nbr.in_bounds(mundane) and nbr.index_into(mundane) != "#":
                yield 1, nbr

    for start in entry_squares:
        def process(cost, coord):
            if coord == start: return
            if coord in entry_squares:
                results[entry_squares[start]][-entry_squares[coord]] = cost + 1
        breadth_first(start, neighbors, process)

    return results

mundane_costs = {name: get_mundane_costs(mundane) for name, (_, mundane) in rooms.items()}

# step 2: but this doesn't really help, because higher-level maps don't have only one
# entrance and exit i can't afford to calculate the distance between each entrance
# and exit, there are too many. in the full thing there are 19^9 entrance squares,
# which is already way too many

# but wait! i think the recursive expansions have the same property because only
# certain rooms can be on the outside! any room on the outside of a recursive
# expansion except in the center of the expansion has the exit blocked off,
# so it doesn't actually matter!

# but of course this isn't actually true in the example, only in the full input. what
# a sleazy trick. although the other entrances don't matter in the test because they
# only lead to each other, so it still works.

# let's make sure this is really true
if SHOULD_CHECK_MUNDANES:
    for name, (rec_map, _) in rooms.items():
        for idx in range(len(rec_map)):
            if idx == len(rec_map) // 2: continue

            w_entry = Coord2D(0, idx)
            subroom = w_entry.index_into(rec_map)
            assert len(mundane_costs[subroom][Coord2D(1,0)]) == 0

            e_entry = Coord2D(len(rec_map) - 1, idx)
            subroom = e_entry.index_into(rec_map)
            assert len(mundane_costs[subroom][Coord2D(-1,0)]) == 0

            n_entry = Coord2D(idx, 0)
            subroom = n_entry.index_into(rec_map)
            assert len(mundane_costs[subroom][Coord2D(0, 1)]) == 0

            s_entry = Coord2D(idx, len(rec_map) - 1)
            subroom = s_entry.index_into(rec_map)
            assert len(mundane_costs[subroom][Coord2D(0, -1)]) == 0


def get_recursive_costs(rec_map, previous_costs):
    results = {entry: dict() for entry in ORTHO_DIRS}
    entry_squares = {
        (-dir + Coord2D(1, 1)) * ((len(rec_map) - 1) // 2) : dir for dir in ORTHO_DIRS
    }

    def neighbors(state):
        coord, entry_dir = state
        if not coord.in_bounds(rec_map):
            # if we've exited, stop trying
            return
        name = coord.index_into(rec_map)
        for move_dir, cost in previous_costs[name][entry_dir].items():
            nbr = coord + move_dir
            yield cost, (nbr, move_dir)

    for start, entry_dir in entry_squares.items():
        def process(cost, state):
            coord, exit_dir = state
            if not coord.in_bounds(rec_map):
                results[entry_dir][exit_dir] = cost

        breadth_first((start, entry_dir), neighbors, process)
    return results

expansion_1_costs = {name: get_recursive_costs(rec_map, mundane_costs) for name, (rec_map, _) in rooms.items()}

expansion_costs = expansion_1_costs
for exp in range(1, 8):
    print(f"expansion {exp} starting")
    expansion_costs = {name: get_recursive_costs(rec_map, expansion_costs) for name, (rec_map, _) in rooms.items()}

final_T_costs = get_recursive_costs(rooms["T"][0], expansion_costs)
print(final_T_costs[Coord2D(1,0)][Coord2D(1,0)] - 1)
