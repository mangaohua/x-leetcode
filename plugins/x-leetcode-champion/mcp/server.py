#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PLUGIN_ROOT.parents[1]
XLC = REPO_ROOT / "scripts" / "xlc.py"


def send(message: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def tool(name: str, description: str, properties: dict[str, Any], required: list[str]) -> dict[str, Any]:
    return {
        "name": name,
        "description": description,
        "inputSchema": {
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False,
        },
    }


TOOLS = [
    tool(
        "xlc_run",
        "Run a local solution with optional expected-output comparison.",
        {
            "slot": {"type": "string"},
            "lang": {"type": "string"},
            "source": {"type": "string"},
            "input": {"type": "string"},
            "expected": {"type": "string"},
            "timeout": {"type": "number"},
        },
        ["slot", "lang", "input"],
    ),
    tool(
        "xlc_bench",
        "Benchmark a local solution repeatedly.",
        {
            "slot": {"type": "string"},
            "lang": {"type": "string"},
            "source": {"type": "string"},
            "input": {"type": "string"},
            "expected": {"type": "string"},
            "repeat": {"type": "integer"},
            "timeout": {"type": "number"},
        },
        ["slot", "lang", "input"],
    ),
    tool(
        "xlc_fuzz",
        "Compare fast and slow solutions across generated random inputs.",
        {
            "slot": {"type": "string"},
            "fast_lang": {"type": "string"},
            "fast": {"type": "string"},
            "slow_lang": {"type": "string"},
            "slow": {"type": "string"},
            "generator": {"type": "string"},
            "cases": {"type": "integer"},
            "start_seed": {"type": "integer"},
        },
        ["slot", "fast_lang", "fast", "slow_lang", "slow", "generator"],
    ),
    tool(
        "xlc_gate",
        "Check whether a solution is eligible for Xiaomi OJ submission.",
        {
            "slot": {"type": "string"},
            "leetcode_accepted": {"type": "boolean"},
            "leetcode_percentile": {"type": "number"},
            "samples_passed": {"type": "boolean"},
            "fuzz_passed": {"type": "boolean"},
            "bench_ms": {"type": "number"},
            "target_ms": {"type": "number"},
            "remaining_submissions": {"type": "integer"},
            "user_approved": {"type": "boolean"},
        },
        ["slot", "bench_ms", "remaining_submissions"],
    ),
    tool(
        "xlc_record_submit",
        "Append a LeetCode, Xiaomi OJ, or local submission record.",
        {
            "slot": {"type": "string"},
            "platform": {"type": "string", "enum": ["leetcode", "xiaomi-oj", "local"]},
            "lang": {"type": "string"},
            "status": {"type": "string"},
            "runtime_ms": {"type": "number"},
            "memory_mb": {"type": "number"},
            "percentile": {"type": "number"},
            "url": {"type": "string"},
            "note": {"type": "string"},
        },
        ["slot", "platform", "lang", "status"],
    ),
]


def run_xlc(args: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, str(XLC), *args],
        cwd=str(REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    text = proc.stdout
    if proc.stderr:
        text += "\n[stderr]\n" + proc.stderr
    return proc.returncode, text


def call_tool(name: str, params: dict[str, Any]) -> tuple[bool, str]:
    if name == "xlc_run":
        args = ["run", params["slot"], "--lang", params["lang"], "--input", params["input"], "--json"]
        if params.get("source"):
            args += ["--source", params["source"]]
        if params.get("expected"):
            args += ["--expected", params["expected"]]
        if params.get("timeout") is not None:
            args += ["--timeout", str(params["timeout"])]
        code, text = run_xlc(args)
        return code == 0, text

    if name == "xlc_bench":
        args = ["bench", params["slot"], "--lang", params["lang"], "--input", params["input"]]
        if params.get("source"):
            args += ["--source", params["source"]]
        if params.get("expected"):
            args += ["--expected", params["expected"]]
        if params.get("repeat") is not None:
            args += ["--repeat", str(params["repeat"])]
        if params.get("timeout") is not None:
            args += ["--timeout", str(params["timeout"])]
        code, text = run_xlc(args)
        return code == 0, text

    if name == "xlc_fuzz":
        args = [
            "fuzz",
            params["slot"],
            "--fast-lang",
            params["fast_lang"],
            "--fast",
            params["fast"],
            "--slow-lang",
            params["slow_lang"],
            "--slow",
            params["slow"],
            "--generator",
            params["generator"],
        ]
        if params.get("cases") is not None:
            args += ["--cases", str(params["cases"])]
        if params.get("start_seed") is not None:
            args += ["--start-seed", str(params["start_seed"])]
        code, text = run_xlc(args)
        return code == 0, text

    if name == "xlc_gate":
        args = ["gate", params["slot"], "--bench-ms", str(params["bench_ms"]), "--remaining-submissions", str(params["remaining_submissions"])]
        if params.get("leetcode_accepted"):
            args.append("--leetcode-accepted")
        if params.get("leetcode_percentile") is not None:
            args += ["--leetcode-percentile", str(params["leetcode_percentile"])]
        if params.get("samples_passed"):
            args.append("--samples-passed")
        if params.get("fuzz_passed"):
            args.append("--fuzz-passed")
        if params.get("target_ms") is not None:
            args += ["--target-ms", str(params["target_ms"])]
        if params.get("user_approved"):
            args.append("--user-approved")
        code, text = run_xlc(args)
        return code == 0, text

    if name == "xlc_record_submit":
        args = [
            "record-submit",
            params["slot"],
            "--platform",
            params["platform"],
            "--lang",
            params["lang"],
            "--status",
            params["status"],
        ]
        for key, flag in [
            ("runtime_ms", "--runtime-ms"),
            ("memory_mb", "--memory-mb"),
            ("percentile", "--percentile"),
            ("url", "--url"),
            ("note", "--note"),
        ]:
            if params.get(key) is not None:
                args += [flag, str(params[key])]
        code, text = run_xlc(args)
        return code == 0, text

    return False, f"unknown tool: {name}"


def handle(message: dict[str, Any]) -> None:
    method = message.get("method")
    msg_id = message.get("id")

    if method == "initialize":
        send({
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2025-03-26",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "x-leetcode-tools", "version": "0.1.0"},
            },
        })
        return

    if method == "notifications/initialized":
        return

    if method == "tools/list":
        send({"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}})
        return

    if method == "tools/call":
        params = message.get("params") or {}
        ok, text = call_tool(params.get("name", ""), params.get("arguments") or {})
        send({
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "content": [{"type": "text", "text": text}],
                "isError": not ok,
            },
        })
        return

    if msg_id is not None:
        send({
            "jsonrpc": "2.0",
            "id": msg_id,
            "error": {"code": -32601, "message": f"method not found: {method}"},
        })


def main() -> int:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            handle(json.loads(line))
        except Exception as exc:
            send({
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32603, "message": str(exc)},
            })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

