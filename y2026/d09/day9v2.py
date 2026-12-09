from coord_utils import Coord2D
from framedict import FrameDict

POSSIBLE_CONNS = {
    ".": {Coord2D(0, -1), Coord2D(-1, 0), Coord2D(1, 0), Coord2D(0, 1)},
    "#": set(),
    "|": {Coord2D(0, -1), Coord2D(0, 1)},
    "-": {Coord2D(-1, 0), Coord2D(1, 0)},
    "F": {Coord2D(0, 1), Coord2D(1, 0)},
    "7": {Coord2D(0, 1), Coord2D(-1, 0)},
    "J": {Coord2D(0, -1), Coord2D(-1, 0)},
    "L": {Coord2D(0, -1), Coord2D(1, 0)},
}


def parse(line):
    return [set(POSSIBLE_CONNS[char]) for char in line]


with open("test.txt") as f:
    lines = [parse(line.rstrip()) for line in f]


def safe_get(grid, x, y):
    if y < 0 or y >= len(lines) or x < 0 or x >= len(grid[y]):
        return set()
    return grid[y][x]

def prove_everything(grid):
    updated = True
    while updated:
        updated = False
        for y, line in enumerate(grid):
            for x, conns in enumerate(line):
                removals = set()
                for conn in conns:
                    target = Coord2D(x, y) + conn
                    if -conn not in safe_get(grid, *target):
                        removals.add(conn)
                if len(removals) > 0:
                    updated = True
                    conns -= removals

                if len(conns) <= 2: continue
                forced_conns = set()
                for conn in conns:
                    target = Coord2D(x, y) + conn
                    if len(safe_get(grid, *target)) == 2:
                        forced_conns.add(conn)
                if len(forced_conns) == 2:
                    updated = True
                    conns &= forced_conns


prove_everything(lines)

TRACE_SHAPES = {
    frozenset(conns): shape for shape, conns in POSSIBLE_CONNS.items()
}

fixed_grid = [
    [TRACE_SHAPES[frozenset(conns)] if frozenset(conns) in TRACE_SHAPES else "." for conns in line]
    for line in lines
]

COSTS = {
    "#": 0,
    ".": 0,
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

def cost(x, y, tile):
    return COSTS[tile] * (1 + y + 1000 * x)

print(sum(cost(x, y, tile) for y, line in enumerate(fixed_grid) for x, tile in enumerate(line)))



# part 2: i really do not want to write a solver for this myself but it looks like i have to
# because the z3 solution is taking a LONG TIME

grid_dict = FrameDict()
for y, line in enumerate(lines):
    for x, conns in enumerate(line):
        grid_dict[Coord2D(x, y)] = frozenset(conns)

def safe_get_dict(x, y):
    if Coord2D(x, y) in grid_dict:
        return grid_dict[Coord2D(x, y)]
    else:
        return set()

def prove_everything_dict():
    updated = True
    while updated:
        updated = False
        for y in range(len(lines)):
            for x in range(len(lines[y])):
                removals = set()
                conns = grid_dict[Coord2D(x, y)]
                for conn in conns:
                    target = Coord2D(x, y) + conn
                    if -conn not in safe_get_dict(*target):
                        removals.add(conn)
                if len(removals) > 0:
                    updated = True
                    conns = conns - removals
                    grid_dict[Coord2D(x, y)] = frozenset(conns)

                if len(conns) <= 2: continue
                forced_conns = set()
                for conn in conns:
                    target = Coord2D(x, y) + conn
                    if len(safe_get_dict(*target)) == 2:
                        forced_conns.add(conn)
                if len(forced_conns) == 2:
                    updated = True
                    conns = forced_conns
                    grid_dict[Coord2D(x, y)] = frozenset(conns)

                

def recursive_solve():
    prove_everything_dict()
    # find an unsolved point
    for y in range(len(lines)):
        for x in range(len(lines[y])):
            conns = grid_dict[Coord2D(x, y)]
            if len(conns) <= 2: continue
            # this point is unsolved, try all possible shapes in subframes
            for shape in TRACE_SHAPES:
                if len(shape) != 2: continue
                if not (shape < conns): continue
                # shape is a possibility
                grid_dict.push()
                grid_dict[Coord2D(x, y)] = frozenset(shape)
                if recursive_solve(): return True
                grid_dict.pop()
            # if we tried all shapes and failed, just bail
            return False
    # couldn't find an unsolved point, we must be done!
    return True

assert recursive_solve()

final_grid = [[TRACE_SHAPES[grid_dict[Coord2D(x, y)]] for x in range(len(lines[y]))] for y in range(len(lines))]

for line in final_grid:
    print("".join(line))

print(sum(cost(x, y, tile) for y, line in enumerate(final_grid) for x, tile in enumerate(line)))
