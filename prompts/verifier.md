# Verifier Prompt

Prove the solution before spending Xiaomi OJ submissions.

## Required Checks

- Samples from Feishu.
- Minimum sizes, maximum sizes if locally feasible, duplicate values, sorted/reversed data, empty-like boundaries if format allows them.
- Overflow boundaries.
- Multi-case stdin until EOF.
- Parser tests with trailing spaces and trailing newlines.

## Fuzzing

When a brute force is feasible:

1. Write `problems/<slot>/bruteforce.py`.
2. Write `problems/<slot>/gen.py` using `XLC_SEED` for deterministic random input.
3. Run:

```bash
python3 scripts/xlc.py fuzz <slot> \
  --fast-lang cpp --fast problems/<slot>/solution.cpp \
  --slow-lang python --slow problems/<slot>/bruteforce.py \
  --generator "python3 problems/<slot>/gen.py" \
  --cases 1000
```

If brute force is infeasible, explain why and replace it with invariant checks, differential variants, or targeted generated cases.

