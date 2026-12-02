COLORS = {
    'r': 0,
    'o': 1,
    'y': 2,
    'g': 3,
    'b': 4,
    'v': 5,
}


def parse(line):
    return [COLORS[c] for c in line]


with open("input.txt") as f:
    lines = [parse(line.rstrip()) for line in f]

program = lines[0]

def evaluate(program):
    position = 0
    current_color = 0
    for step in program:
        if step <= current_color:
            position += 6
        current_color = step
    return position + current_color

print(evaluate(program))


# all 0 first, then other colors in reverse order: 00000555544444333222222111
program.sort(key=lambda x: (6 - x) % 6 )
print(evaluate(program))
