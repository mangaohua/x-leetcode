import os
import random

seed = int(os.environ.get("XLC_SEED", "0"))
rng = random.Random(seed)
n = rng.randint(2, 12)
arr = [rng.randint(1, 30) for _ in range(n)]
print(n)
print(*arr)

