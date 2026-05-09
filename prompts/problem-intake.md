# Problem Intake Prompt

Extract the problem precisely before solving.

## Sources

- Xiaomi OJ contest page: refresh rankings, remaining submissions, and problem slot.
- Xiaomi OJ problem page: capture problem number, title, language tabs, remaining submissions, and Feishu statement link.
- Feishu statement: capture stdin/stdout format, samples, and LeetCode original URL.
- leetcode.cn original: capture constraints, return type, examples, and edge conditions that Feishu may omit.

## Output

Write `problems/<slot>/statement.md` with:

- Slot and OJ problem ID.
- Title and LeetCode ID.
- OJ URL, Feishu URL, LeetCode URL.
- Input format and output format for Xiaomi OJ.
- Constraints and hidden assumptions.
- Samples as `tests/sample.in` and `tests/sample.out`.
- Current runtime leaderboard target for the slot.
- Daily remaining submissions.

Do not start implementation until the stdin/stdout contract is unambiguous.

