import sys

data = list(map(int, sys.stdin.buffer.read().split()))
out = []
p = 0
while p < len(data):
    n = data[p]
    p += 1
    a = data[p:p + n]
    p += n
    out.append(str(max(a) if a else 0))
sys.stdout.write("\n".join(out))

