# Optimizer Prompt

Write original, high-performance stdin/stdout code.

## Defaults

- Start with C or C++ for runtime.
- Use flat arrays and contiguous memory where practical.
- Avoid unnecessary heap churn, hash maps, virtual dispatch, regex, exceptions, streams in hot loops, and recursive depth risks.
- Use fast input and buffered output.
- Keep integer widths explicit; use `long long`/`int64_t` when overflow is plausible.

## Variant Strategy

- Implement the clearest optimal algorithm first.
- Benchmark at least one lower-constant variant when the leaderboard target is tight.
- Prefer correctness plus measured speed over speculative micro-optimization.
- Leave code comments only for non-obvious invariants or transformations.

## Xiaomi OJ Adapter

The submitted file must contain a complete program. It reads all test cases from `stdin` until EOF when the Feishu format shows repeated groups. It prints exactly one answer per required output line.

