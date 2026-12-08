import functools
from math import sqrt

BASE = "rhkgtncq"
START = 1320
LENGTH = 16

# base = "abcde"
# START = 60
# LENGTH = 8

password = BASE
# original part 1 solution (actually computing the whole string)
# superseded by part 2 solution below
# def process(n):
#     global password
#     password += password[n-1:2*n-2][::-1]
#
# n = 1
# while len(password) < START + LENGTH:
#     process(n)
#     n += 1
#
# print(password[START-1:START+LENGTH-1])

START2 = START + 100000000000000
# i don't think python can manage a 100GB string

# i originally calculated a few thousand letters at the start (using the part 1 solution) just to make life easier
# but it's actually not necessary, this works fine recursing all the way down to the seed

def gen_start(k):
    return (k * (k - 1)) // 2

# i doubt functools.cache is really needed here but there's probably no harm in it as long as LENGTH is reasonable
@functools.cache
def calc_letter(target):
    if target < len(password):
        return password[target]
    # figure out which generation target appears in
    # i think there's a closed-form way to figure this out, it's close to sqrt(2*target)
    # but i couldn't get it exact and this works well enough
    added = target - len(BASE)
    generation = max(1, int(sqrt(2 * target)) - 5)
    while gen_start(generation) <= added:
        generation += 1
    generation -= 1
    offset_within_generation = added - gen_start(generation)
    # this is actually (g-1) + (g - owg - 1) because of 1-based indexing in the problem
    original_offset = 2 * generation - offset_within_generation - 2
    return calc_letter(original_offset)


print("".join(calc_letter(i) for i in range(START-1, START+LENGTH-1)))
print("".join(calc_letter(i) for i in range(START2-1, START2+LENGTH-1)))
