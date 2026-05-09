import sys


def solve() -> None:
    data = list(map(int, sys.stdin.buffer.read().split()))
    out = []
    p = 0
    while p < len(data):
        n = data[p]
        p += 1
        a = data[p:p + n]
        p += n
        best = 0
        for i in range(n):
            for j in range(i + 1, n):
                best = max(best, min(a[i], a[j]) * (j - i))
        out.append(str(best))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    solve()

