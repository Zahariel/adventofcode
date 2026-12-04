with open("input.txt") as f:
    lines = [line.rstrip() for line in f]


def solve(line):
    for length in range(1, len(line)):
        proposal = ["?"] * length
        for i, char in enumerate(line):
            if char == "?" or proposal[i % length] == char:
                continue
            if proposal[i % length] == "?":
                proposal[i % length] = char
            else:
                break
        else:
            return length
    return len(line)

print(sum(solve(line) for line in lines))

print(solve("".join(lines)))
