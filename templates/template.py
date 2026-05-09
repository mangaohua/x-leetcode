import sys


def solve() -> None:
    data = list(map(int, sys.stdin.buffer.read().split()))
    out = []
    i = 0
    while i < len(data):
        n = data[i]
        i += 1
        # TODO: parse one case and append one answer.
        out.append(str(n))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    solve()

