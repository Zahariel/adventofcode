from itertools import permutations

with open("input.txt") as f:
    lines = [line.rstrip() for line in f]

# squares = 0
# for y in range(len(lines)):
#     for x1 in range(len(lines[y])):
#         if lines[y][x1] == "#":
#             for x2 in range(x1 + 1, len(lines[y])):
#                 if lines[y][x2] == "#":
#                     edge = x2 - x1
#                     if y + edge < len(lines):
#                         if lines[y+edge][x1] == "#" and lines[y+edge][x2] == "#":
#                             squares += 1
#
# print(squares)


squares = 0
aligned = 0
trees = {(x, y) for y, line in enumerate(lines) for x, char in enumerate(line) if char == "#"}
for ((x1, y1), (x2, y2)) in permutations(trees, 2):
    edge_x = x2 - x1
    edge_y = y2 - y1
    x3, y3 = x1 - edge_y, y1 + edge_x
    x4, y4 = x3 + edge_x, y3 + edge_y
    if (x3, y3) in trees and (x4, y4) in trees:
        squares += 1
        if edge_y == 0:
            aligned += 1

# this will detect a square once for each horizontal edge
print(aligned // 2)
# this should detect a square once for each edge
print(squares // 4)
