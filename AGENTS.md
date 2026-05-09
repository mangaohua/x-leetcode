# x-leetcode Champion Agent Guide

This repository is a portable Codex setup for the 2026 Xiaomi AI Programming Contest. Optimize for the runtime leaderboard first. Memory and code length are secondary unless the user changes the target.

## Contest Contract

- Work on one problem at a time: A, B, C, D, then E unless the user names another order.
- Always refresh the Xiaomi OJ contest page before relying on problem IDs, remaining submissions, rankings, or best runtimes.
- Read input from `stdin` and write answers to `stdout`. Never submit LeetCode class wrappers to Xiaomi OJ.
- The judge forbids network, multithreading, and cheating-style behavior. Do not generate code that uses them.
- Each user has only 20 submissions per problem per day. Treat every Xiaomi OJ submit as scarce.
- Xiaomi judge environment:
  - C: Clang 21 with glib2.0 and uthash
  - C++: Clang 21 with `-std=c++23`
  - Java: OpenJDK 25
  - Python: CPython 3.14 with `sortedcontainers` and `numpy`
  - JavaScript: NodeJS 22.22 with `lodash` and `datastructures-js`

## Required Workflow

1. Use Chrome for authenticated Xiaomi OJ, Feishu, and leetcode.cn pages. Keep browser work read-only until the final explicit submission approval.
2. Extract the OJ problem page, linked Feishu statement, LeetCode original URL, stdin/stdout format, constraints, samples, and current leaderboard target.
3. Research public algorithms and high-performance implementations, then write original code.
4. Prefer C or C++ for runtime unless measured evidence shows another language wins.
5. Build a local harness under `problems/<slot>/` with statement notes, solution, brute force, samples, generated tests, benchmark logs, and submission history.
6. Before Xiaomi OJ submission, pass samples, edge cases, fuzzing against a brute force where feasible, local benchmark, and LeetCode acceptance with top 99% runtime evidence.
7. Run `python3 scripts/xlc.py gate ...` and do not click Xiaomi OJ submit unless the gate passes and the user explicitly approves that exact submission.

## Tooling

- Main CLI: `python3 scripts/xlc.py --help`
- Problem workspace: `python3 scripts/xlc.py init-problem A --leetcode-id 3762 --title "..."`
- Run: `python3 scripts/xlc.py run A --lang cpp --input problems/A/tests/sample.in`
- Bench: `python3 scripts/xlc.py bench A --lang c --input problems/A/tests/max.in --repeat 20`
- Fuzz: `python3 scripts/xlc.py fuzz A --fast-lang cpp --fast problems/A/solution.cpp --slow-lang python --slow problems/A/bruteforce.py --generator "python3 problems/A/gen.py"`
- Gate: `python3 scripts/xlc.py gate A --leetcode-accepted --leetcode-percentile 99 --samples-passed --fuzz-passed --bench-ms 55 --target-ms 60 --remaining-submissions 10 --user-approved`

## Browser Boundaries

- Chrome plugin is the preferred browser surface because it can use the real logged-in Chrome profile.
- LeetCode may be submitted repeatedly for validation. Xiaomi OJ may not.
- If a page asks for login, CAPTCHA, payment, or other user-only action, stop and hand off.
- Never inspect cookies, passwords, local storage, or private profile files.

## Current Contest Snapshot

As of the initial setup, the contest page listed:

- A: LeetCode 3762, `使数组元素相等的最小操作次数`
- B: LeetCode 3797, `统计在矩形格子里移动的路径数目`
- C: LeetCode 3801, `合并有序列表的最小成本`
- D: LeetCode 3841, `查询树上回文路径`
- E: LeetCode 3915, `距离至少为 K 的交替子序列的最大和`

This snapshot is not authoritative. Refresh OJ before real work.

