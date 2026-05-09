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
        l, r, ans = 0, n - 1, 0
        while l < r:
            ans = max(ans, min(a[l], a[r]) * (r - l))
            if a[l] < a[r]:
                l += 1
            else:
                r -= 1
        out.append(str(ans))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    solve()

