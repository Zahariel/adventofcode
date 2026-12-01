from collections import Counter

def parse(line):
    return int(line)


with open("input.txt") as f:
    lines = [parse(line.rstrip()) for line in f]


counter = Counter(lines)
[(first, _), (second, _), (third, _)] = counter.most_common(3)
print(first * second * third)

[(first, _), (second, _), (third, _)] = counter.most_common()[-3:]
print(first * second * third)
