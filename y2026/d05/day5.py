from parsy import seq, string, regex, whitespace, decimal_digit

from parsing import number


def parse(line):
    return regex(r"\[([^]]+)\]", group=1).sep_by(whitespace).parse(line)


with open("input.txt") as f:
    lines = [parse(line.rstrip()) for line in f]

raw_buttons = lines[0]

def parse_button(button):
    num_parser = number.map(lambda n: lambda x: x * 10 + n)
    times_parser = (string("*") >> number).map(lambda n: lambda x: x * n)
    div_parser = (string("/") >> number).map(lambda n: lambda x: x // n)
    arrow_parser = seq(decimal_digit, string("->") >> decimal_digit).map(lambda p: lambda x: int(str(x).replace(p[0], p[1])))
    oct_parser = string("oct").result(lambda x: int(f"{x:o}"))
    bksp_parser = string("bksp").result(lambda x: x // 10)
    # arrow_parser has to be before num_parser or | guesses wrong
    return (arrow_parser | num_parser | times_parser | div_parser | oct_parser | bksp_parser).parse(button)

actions = [parse_button(button) for button in raw_buttons]

numbers = set()
for act1 in actions:
    numbers.add(act1(0))
    for act2 in actions:
        numbers.add(act1(act2(0)))
        for act3 in actions:
            numbers.add(act1(act2(act3(0))))

print(sum(numbers))

def press_button(action, current):
    result = action(current)
    if result > 9999:
        return current
    else:
        return result

all_numbers = {0}
last_round = {0}

while True:
    new_numbers = {press_button(action, current) for action in actions for current in last_round}
    if new_numbers <= all_numbers:
        break
    last_round = new_numbers - all_numbers
    all_numbers |= new_numbers

print(sum(all_numbers))

