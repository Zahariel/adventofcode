import operator

import portion as P
from parsy import seq, string, whitespace

from parsing import number


def parse(line):
    plus_op = (string("acc + ") >> number).map(lambda n: (n, 1))
    minus_op = (number << string(" - acc")).map(lambda n: (n, -1))
    main_part = string("acc = ") >> (plus_op | minus_op)
    guard = seq(string(" if acc ") >> (string("<").result(operator.lt) | string(">").result(operator.gt)), whitespace >> number).map(tuple)
    parser = seq(main_part, guard.optional())
    return parser.parse(line)

with open("input.txt") as f:
    lines = [parse(line.rstrip()) for line in f]


def perform(instruction, acc):
    (addend, mult), guard = instruction
    if guard is not None:
        oper, val = guard
        if not oper(acc, val):
            return acc

    return addend + acc * mult

acc = 2026
for line in lines:
    acc = perform(line, acc)

print(acc)


# part 2: now do it in reverse!

class IntInterval(P.AbstractDiscreteInterval):
    _step = 1

IP = P.create_api(IntInterval)

def reverse(instruction, lo_out, hi_out):
    (addend, mult), guard = instruction

    # invert the base instruction
    lo_in = mult * (lo_out - addend)
    hi_in = mult * (hi_out - addend)
    if lo_in > hi_in:
        lo_in, hi_in = hi_in, lo_in

    raw_result = IP.closed(lo_in, hi_in)

    if guard is None:
        # with no guard, that's the only possibility
        return raw_result

    oper, val = guard

    if oper(0, 1):
        guarder = IP.open(-IP.inf, val)
    else:
        guarder = IP.open(val, IP.inf)

    return (raw_result & guarder) | (IP.closed(lo_out, hi_out) - guarder)


def get_size(portion):
    return sum(atom.upper - atom.lower + 1 for atom in portion)

values = IP.singleton(2026)
for idx, line in reversed(list(enumerate(lines))):
    next_values = IP.empty()
    for atom in values:
        next_values |= reverse(line, atom.lower, atom.upper)

    print(idx, get_size(next_values))
    values = next_values

print(get_size(values))
