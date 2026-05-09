# x-leetcode Champion Codex Pack

Portable Codex configuration for the 2026 Xiaomi AI Programming Contest. It packages a repo-local plugin, skill, prompts, deterministic verification scripts, language templates, and an optional MCP server.

## Install

From this repository root:

```bash
codex plugin marketplace add /Users/mangaohua/src/x-leetcode
```

On another machine, replace the path with that checkout path. The optional MCP server is declared in the plugin manifest. If you want to register it manually:

```bash
codex mcp add x-leetcode-tools -- python3 /path/to/x-leetcode/plugins/x-leetcode-champion/mcp/server.py
```

## Use

Start Codex from this repo and invoke the skill:

```text
Use $x-leetcode-champion to work on Xiaomi OJ problem A. Do not submit until the gate passes.
```

Core assets:

- `AGENTS.md`: repository-level execution contract.
- `prompts/`: master, intake, research, optimization, verification, submit-gate, and subagent prompts.
- `scripts/xlc.py`: local runner, benchmarker, fuzzer, submission gate, and submission log tool.
- `templates/`: stdin/stdout language templates.
- `plugins/x-leetcode-champion/`: Codex plugin, skill, and optional MCP server.

## Submit Rule

Xiaomi OJ submissions are scarce: 20 per problem per day. Use LeetCode and local testing first. The final Xiaomi OJ click needs an explicit user approval for that exact code and language.

