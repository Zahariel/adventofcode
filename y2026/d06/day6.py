from collections import defaultdict

from parsy import seq, string

from coord_utils import Coord2D
from parsing import number


def parse(line):
    return seq(number, string("-") >> number.sep_by(string(","))).map(tuple).parse(line)

file = "input.txt"
SIZE = 41
TARGET_1 = Coord2D(47,30)
TARGET_2 = Coord2D(29,59)
TARGET_3 = Coord2D(56,35)
VICTIM = 2026

# file = "test.txt"
# SIZE = 3
# TARGET_1 = Coord2D(11, 20)
# TARGET_2 = Coord2D(10, 22)
# TARGET_3 = Coord2D(12, 20)
# VICTIM = 7

with open(file) as f:
    lines = [parse(line.rstrip()) for line in f]

connections = defaultdict(set)
for start, ends in lines:
    connections[start].update(ends)
    for end in ends:
        connections[end].add(start)

corners = []
for start, ends in connections.items():
    if len(ends) == 2:
        corners.append(start)


raw_coords = dict()
placements = dict()
raw_coords[corners[0]] = Coord2D(0, 0)
placements[Coord2D(0,0)] = corners[0]

# first do north edge
prev = corners[0]
for x in range(1, SIZE):
    # the very first one here is arbitrary but the rest are forced
    candidate = [conn for conn in connections[prev] if len(connections[conn]) < 4 and conn not in raw_coords][0]
    raw_coords[candidate] = Coord2D(x, 0)
    placements[Coord2D(x, 0)] = candidate
    prev = candidate
assert placements[Coord2D(SIZE-1, 0)] in corners

# now west edge
prev = corners[0]
for y in range(1, SIZE):
    candidate = [conn for conn in connections[prev] if len(connections[conn]) < 4 and conn not in raw_coords][0]
    raw_coords[candidate] = Coord2D(0, y)
    placements[Coord2D(0, y)] = candidate
    prev = candidate
assert placements[Coord2D(0, SIZE-1)] in corners

# now fill out the rest
for x in range(1, SIZE):
    for y in range(1, SIZE):
        node_above = placements[Coord2D(x, y-1)]
        node_left = placements[Coord2D(x-1, y)]
        candidate = [node for node in connections[node_above] & connections[node_left] if node not in raw_coords][0]
        raw_coords[candidate] = Coord2D(x, y)
        placements[raw_coords[candidate]] = candidate

# this is the center
print(placements[Coord2D(SIZE//2, SIZE//2)])


# now transform this grid to match the given coords
# i KNOW there is a better way to do this involving matrix inversion but i didn't want to derive it and i know this will work
coords = {n:c for n, c in raw_coords.items()}

s_1_to_2, t_1_to_2 = TARGET_2 - TARGET_1
s_1_to_3, t_1_to_3 = TARGET_3 - TARGET_1

x_1_to_2, y_1_to_2 = coords[2] - coords[1]
x_1_to_3, y_1_to_3 = coords[3] - coords[1]

if abs(s_1_to_2) == abs(y_1_to_2) and abs(s_1_to_3) == abs(y_1_to_3) and abs(t_1_to_2) == abs(x_1_to_2) and abs(t_1_to_3) == abs(x_1_to_3):
    # need to swap x and y
    coords = {n:Coord2D(y, x) for n, (x, y) in coords.items()}
    x_1_to_2, y_1_to_2 = coords[2] - coords[1]
    x_1_to_3, y_1_to_3 = coords[3] - coords[1]

assert abs(x_1_to_2) == abs(s_1_to_2)
assert abs(y_1_to_2) == abs(t_1_to_2)
assert abs(x_1_to_3) == abs(s_1_to_3)
assert abs(y_1_to_3) == abs(t_1_to_3)

if s_1_to_2 == -x_1_to_2:
    # need to invert x
    assert s_1_to_3 == -x_1_to_3
    coords = {n:Coord2D(-x, y) for n, (x, y) in coords.items()}
    x_1_to_2, y_1_to_2 = coords[2] - coords[1]
    x_1_to_3, y_1_to_3 = coords[3] - coords[1]

assert x_1_to_2 == s_1_to_2
assert x_1_to_3 == s_1_to_3

if t_1_to_2 == -y_1_to_2:
    # need to invert y
    assert t_1_to_3 == -y_1_to_3
    coords = {n:Coord2D(x, -y) for n, (x, y) in coords.items()}
    x_1_to_2, y_1_to_2 = coords[2] - coords[1]
    x_1_to_3, y_1_to_3 = coords[3] - coords[1]

assert y_1_to_2 == t_1_to_2
assert y_1_to_3 == t_1_to_3

translation = TARGET_1 - coords[1]
coords = {n:coord + translation for n, coord in coords.items()}
assert coords[1] == TARGET_1
assert coords[2] == TARGET_2
assert coords[3] == TARGET_3
print(f"{coords[VICTIM].x},{coords[VICTIM].y}")
