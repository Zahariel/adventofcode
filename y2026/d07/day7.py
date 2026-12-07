from collections import defaultdict
from itertools import combinations

from parsy import seq, string

from coord_utils import Coord2D
from parsing import number, word


class Instruction():
    pass


class AbsInstruction(Instruction):
    __match_args__ = ('x', 'y')

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"({self.x}, {self.y})"

    def __eq__(self, other):
        if isinstance(other, AbsInstruction):
            return self.x == other.x and self.y == other.y
        else:
            return NotImplemented

    def __hash__(self):
        return hash((self.x, self.y))

class RelInstruction(Instruction):
    __match_args__ = ('x', 'y', 'base')

    def __init__(self, x, y, base):
        self.x = x
        self.y = y
        self.base = base

    def __repr__(self):
        return f"{self.base} + ({self.x}, {self.y})"

    def __eq__(self, other):
        if isinstance(other, RelInstruction):
            return self.x == other.x and self.y == other.y and self.base == other.base
        else:
            return NotImplemented

    def __hash__(self):
        return hash((self.x, self.y, self.base))

class BetweenInstruction(Instruction):
    __match_args__ = ('fst', 'snd')

    def __init__(self, fst, snd):
        self.fst = fst
        self.snd = snd

    def __repr__(self):
        return f"{self.fst}--><--{self.snd}"

    def __eq__(self, other):
        if isinstance(other, BetweenInstruction):
            return self.fst == other.fst and self.snd == other.snd
        else:
            return NotImplemented

    def __hash__(self):
        return hash((self.fst, self.snd))

def parse(line) -> tuple[str, Instruction]:
    abs_parser = string("at ") >> seq(number, string(",") >> number).combine(AbsInstruction)
    rel_parser = seq(number, string(",") >> number, string(" from ") >> word).combine(RelInstruction)
    bet_parser = seq(string("between ") >> word, string(" and ") >> word).combine(BetweenInstruction)

    return seq(word, string(" is ") >> (abs_parser | rel_parser | bet_parser)).map(tuple).parse(line)


with open("input.txt") as f:
    lines = [parse(line.rstrip()) for line in f]


instructions = dict(lines)

# superseded by below
# @functools.cache
# def evaluate(name):
#     match instructions[name]:
#         case AbsInstruction(x, y):
#             return Coord2D(x, y)
#         case RelInstruction(x, y, base):
#             return evaluate(base) + Coord2D(x, y)
#         case BetweenInstruction(fst, snd):
#             return (evaluate(fst) + evaluate(snd)) // 2
#     return None
#
# print(evaluate("SHOVEL"))

# haha this is so much harder now, we need to use reverse relations too

class BeyondInstruction(Instruction):
    __match_args__ = ('start', 'midpoint')

    def __init__(self, start, midpoint):
        self.start = start
        self.midpoint = midpoint

    def __repr__(self):
        return f"{self.start}-->{self.midpoint}-->"

relations = defaultdict(set)
memory = dict()

for name, inst in lines:
    relations[name].add(inst)
    match inst:
        case AbsInstruction(x, y):
            memory[name] = Coord2D(x, y)
        case RelInstruction(x, y, base):
            relations[base].add(RelInstruction(-x, -y, name))
        case BetweenInstruction(fst, snd):
            relations[fst].add(BeyondInstruction(snd, name))
            relations[snd].add(BeyondInstruction(fst, name))
            relations[name].add(BetweenInstruction(snd, fst))

# we need logic to find aliased points
for left, right in combinations(relations.keys(), 2):
    duplicates = relations[left].intersection(relations[right])
    if len(duplicates) > 0:
        relations[left].add(RelInstruction(0, 0, right))
        relations[right].add(RelInstruction(0, 0, left))


last_count = len(memory)
while "X" not in memory:
    for name in relations.keys() - memory.keys():
        for relation in relations[name]:
            match relation:
                case RelInstruction(x, y, base):
                    if base in memory:
                        print(f"placed {name} relative to {base}")
                        memory[name] = memory[base] + Coord2D(x, y)
                        break
                case BeyondInstruction(start, midpoint):
                    if start in memory and midpoint in memory:
                        print(f"placed {name} beyond {midpoint} from {start}")
                        memory[name] = 2 * memory[midpoint] - memory[start]
                        break
                case BetweenInstruction(fst, snd):
                    if fst in memory and snd in memory:
                        print(f"placed {name} between {fst} and {snd}")
                        memory[name] = (memory[fst] + memory[snd]) // 2
                        break
    if len(memory) == last_count:
        print("stuck, still trying to place", (relations.keys() - memory.keys()))
        break
    last_count = len(memory)

# this actually still works
print(memory["SHOVEL"])

deps = set()
checked = set()
def find_deps(name):
    if name in memory:
        deps.add(name)
        return
    if name in checked:
        return
    checked.add(name)
    for relation in relations[name]:
        match relation:
            case RelInstruction(x, y, base):
                find_deps(base)
            case BeyondInstruction(start, midpoint):
                find_deps(start)
                find_deps(midpoint)
            case BetweenInstruction(fst, snd):
                find_deps(fst)
                find_deps(snd)

find_deps("X")

def print_relation(relation):
    match relation:
        case RelInstruction(x, y, base):
            if base in memory:
                return "nothing"
            else:
                return base
        case BeyondInstruction(start, midpoint):
            if start in memory and midpoint in memory:
                return "nothing"
            else:
                return str({start, midpoint} - memory.keys())
        case BetweenInstruction(fst, snd):
            if fst in memory and snd in memory:
                return "nothing"
            else:
                return str({fst, snd} - memory.keys())
    return ""

for name in (relations.keys() - memory.keys()):
    print(f"{name} needs {' or '.join([print_relation(rel) for rel in relations[name]])}")

# this doesn't
print(memory["X"])

