# Submit Gate Prompt

Use this prompt immediately before any Xiaomi OJ submission.

## Gate Inputs

- Problem slot and OJ problem ID.
- Final source path and language.
- Remaining Xiaomi OJ submissions today.
- LeetCode acceptance URL or screenshot evidence.
- LeetCode runtime percentile, target 99% or better.
- Local sample/fuzz status.
- Local benchmark median/best runtime and target.
- User approval for the exact final code and language.

## Command

Run `scripts/xlc.py gate` with the real numbers. Example:

```bash
python3 scripts/xlc.py gate E \
  --leetcode-accepted \
  --leetcode-percentile 99.3 \
  --samples-passed \
  --fuzz-passed \
  --bench-ms 47 \
  --target-ms 55 \
  --remaining-submissions 10 \
  --user-approved
```

If the gate fails, do not submit. Explain the failing checks and continue local work.

