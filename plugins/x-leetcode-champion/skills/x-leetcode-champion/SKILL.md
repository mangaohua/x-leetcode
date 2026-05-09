---
name: x-leetcode-champion
description: Use for Xiaomi OJ / LeetCode-derived AI programming contest work where Codex must read authenticated Chrome pages, research algorithms, write stdin/stdout solutions, run local benchmarks and fuzz tests, preserve scarce submissions, and submit only after an explicit gate.
---

# x-leetcode Champion

Use this skill for the Xiaomi AI Programming Contest and similar LeetCode-derived OJ contests.

## Non-negotiables

- Optimize for Xiaomi OJ runtime first unless the user explicitly changes the target.
- Work on exactly one problem at a time.
- Never submit LeetCode class wrappers to Xiaomi OJ; adapt to stdin/stdout.
- Do not generate solution code that uses network access, multithreading, or cheating behavior.
- Treat Xiaomi OJ submissions as scarce: 20 per problem per day.
- Do not click the Xiaomi OJ submit button until `scripts/xlc.py gate` passes and the user explicitly approves the exact final submission.

## Workflow

1. Locate the repo root by finding `AGENTS.md` and `scripts/xlc.py`.
2. Read `prompts/master.md`, then the most relevant prompt for the phase:
   - `prompts/problem-intake.md`
   - `prompts/algorithm-research.md`
   - `prompts/optimizer.md`
   - `prompts/verifier.md`
   - `prompts/submit-gate.md`
3. Use Chrome for authenticated Xiaomi OJ, Feishu, and leetcode.cn pages. Keep OJ work read-only until final approval.
4. Create or update `problems/<slot>/` with statement notes, samples, source files, brute force, generator, benchmark logs, and submission history.
5. Prefer C/C++ for runtime. Benchmark other languages only when the problem shape gives them a credible advantage.
6. Use `python3 scripts/xlc.py run`, `bench`, `fuzz`, `gate`, and `record-submit` instead of ad hoc shell snippets whenever possible.

## Evidence Required Before OJ

- OJ page refreshed: problem ID, linked Feishu page, remaining submissions, and leaderboard target captured.
- LeetCode original accepted and runtime reaches top 99% or better.
- Local samples and edge cases pass.
- Fuzzing against brute force passes where feasible.
- Local benchmark reaches or beats the chosen target.
- The user explicitly approves the final Xiaomi OJ submit.

## Subagent Pattern

If subagents are available, use them for independent work:

- `researcher`: public algorithms, editorial notes, known traps.
- `solver`: original optimized implementation.
- `verifier`: brute force, edge cases, fuzzing, parser adaptation.
- `bench-submit-gate`: benchmark, gate report, submission checklist.

If subagents are unavailable, run the same roles serially in the main thread.

