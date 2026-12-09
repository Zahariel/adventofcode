import z3

from coord_utils import Coord2D, ORTHO_DIRS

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


with open("input.txt") as f:
    lines = [parse(line.rstrip()) for line in f]


def safe_get(x, y):
    if y < 0 or y >= len(lines) or x < 0 or x >= len(lines[y]):
        return set()
    return lines[y][x]

updated = True
while updated:
    updated = False
    for y, line in enumerate(lines):
        for x, conns in enumerate(line):
            removals = set()
            for conn in conns:
                target = Coord2D(x, y) + conn
                if -conn not in safe_get(*target):
                    removals.add(conn)
            if len(removals) > 0:
                updated = True
                conns -= removals

            if len(conns) <= 2: continue
            forced_conns = set()
            for conn in conns:
                target = Coord2D(x, y) + conn
                if len(safe_get(*target)) == 2:
                    forced_conns.add(conn)
            if len(forced_conns) == 2:
                updated = True
                conns &= forced_conns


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



# part 2: i really do not want to write a solver for this myself

s = z3.Solver()

vars = [
    [
        (z3.Int(f"order_{x}_{y}"), {
            Coord2D(-1, 0): z3.Bool(f"conn_{x}_{y}_w"),
            Coord2D(1, 0): z3.Bool(f"conn_{x}_{y}_e"),
            Coord2D(0, -1): z3.Bool(f"conn_{x}_{y}_n"),
            Coord2D(0, 1): z3.Bool(f"conn_{x}_{y}_s"),
        })
        for x, _ in enumerate(line)
    ] for y, line in enumerate(fixed_grid)
]

def safe_get_vars(x, y):
    if y < 0 or y >= len(vars) or x < 0 or x >= len(vars[y]):
        return None, None
    return vars[y][x]

def build_order_constraint(x, y, direction):
    order, conns = vars[y][x]
    neighbor, _ = safe_get_vars(*(Coord2D(x, y) + direction))
    if neighbor is None: return False
    return z3.And(conns[direction], order == neighbor + 1)

for y, line in enumerate(fixed_grid):
    for x, cell in enumerate(line):
        order, conns = vars[y][x]
        if cell == "#":
            s.add(order == -1)
            for conn in conns.values():
                s.add(z3.Not(conn))
            continue

        # otherwise enforce loop order
        if x == 0 and y == 0:
            s.add(order == 0)
        else:
            s.add(order > 0)
            s.add(z3.Or(*[build_order_constraint(x, y, dir) for dir in conns]))

        # enforce inclusion in loop
        s.add(z3.PbEq([(conn, 1) for conn in conns.values()], 2))

        # enforce connectivity
        if x > 0:
            _, west_conns = vars[y][x - 1]
            s.add(west_conns[Coord2D(1, 0)] == conns[Coord2D(-1, 0)])
        else:
            s.add(z3.Not(conns[Coord2D(-1, 0)]))
        if x == len(line) - 1:
            s.add(z3.Not(conns[Coord2D(1, 0)]))

        if y > 0:
            _, north_conns = vars[y - 1][x]
            s.add(north_conns[Coord2D(0, 1)] == conns[Coord2D(0, -1)])
        else:
            s.add(z3.Not(conns[Coord2D(0, -1)]))
        if y == len(fixed_grid) - 1:
            s.add(z3.Not(conns[Coord2D(0, 1)]))

        # enforce givens
        if len(lines[y][x]) == 2:
            for conn in lines[y][x]:
                s.add(conns[conn])
            for conn in set(ORTHO_DIRS) - lines[y][x]:
                s.add(z3.Not(conns[conn]))

assert s.check() == z3.sat
m = s.model()

def decide_shape(x, y):
    conns = set()
    for dir, var in vars[y][x][1].items():
        if bool(m[var]):
            conns.add(dir)
    return TRACE_SHAPES[frozenset(conns)]

final_grid = [
    [decide_shape(x, y) for x in range(len(line))]
    for y, line in enumerate(fixed_grid)
]

# for line in final_grid:
#     print("".join(line))

print(sum(cost(x, y, tile) for y, line in enumerate(final_grid) for x, tile in enumerate(line)))
