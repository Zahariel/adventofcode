import z3
from parsy import seq, string

from parsing import number, word


class Instruction:
    pass


class AbsInstruction(Instruction):
    __match_args__ = ('x', 'y')

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"({self.x}, {self.y})"


class RelInstruction(Instruction):
    __match_args__ = ('x', 'y', 'base')

    def __init__(self, x, y, base):
        self.x = x
        self.y = y
        self.base = base

    def __repr__(self):
        return f"{self.base} + ({self.x}, {self.y})"

class BetweenInstruction(Instruction):
    __match_args__ = ('fst', 'snd')

    def __init__(self, fst, snd):
        self.fst = fst
        self.snd = snd

    def __repr__(self):
        return f"{self.fst}--><--{self.snd}"


def parse(line) -> tuple[str, Instruction]:
    abs_parser = string("at ") >> seq(number, string(",") >> number).combine(AbsInstruction)
    rel_parser = seq(number, string(",") >> number, string(" from ") >> word).combine(RelInstruction)
    bet_parser = seq(string("between ") >> word, string(" and ") >> word).combine(BetweenInstruction)

    return seq(word, string(" is ") >> (abs_parser | rel_parser | bet_parser)).map(tuple).parse(line)


with open("input.txt") as f:
    lines = [parse(line.rstrip()) for line in f]


instructions = dict(lines)

s = z3.Solver()

for name, inst in lines:
    match inst:
        case AbsInstruction(x, y):
            s.add(z3.Real(f"{name}_x") == x)
            s.add(z3.Real(f"{name}_y") == y)
        case RelInstruction(x, y, base):
            s.add(z3.Real(f"{name}_x") == z3.Real(f"{base}_x") + x)
            s.add(z3.Real(f"{name}_y") == z3.Real(f"{base}_y") + y)
        case BetweenInstruction(fst, snd):
            s.add(z3.Real(f"{name}_x") == (z3.Real(f"{fst}_x") + z3.Real(f"{snd}_x")) / 2)
            s.add(z3.Real(f"{name}_y") == (z3.Real(f"{fst}_y") + z3.Real(f"{snd}_y")) / 2)

print(s.check())
model = s.model()


shovel_x, shovel_y = z3.Real("SHOVEL_x"), z3.Real("SHOVEL_y")
x_x, x_y = z3.Real("X_x"), z3.Real("X_y")
print(f"{model[shovel_x]},{model[shovel_y]}")
print(f"{model[x_x]},{model[x_y]}")
