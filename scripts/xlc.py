#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
BUILD_ROOT = ROOT / ".xlc_build"

LANG_ALIASES = {
    "c": "c",
    "cc": "cpp",
    "cpp": "cpp",
    "c++": "cpp",
    "py": "python",
    "python": "python",
    "java": "java",
    "js": "javascript",
    "javascript": "javascript",
    "node": "javascript",
}

DEFAULT_SOURCE = {
    "c": "solution.c",
    "cpp": "solution.cpp",
    "python": "solution.py",
    "java": "Main.java",
    "javascript": "solution.js",
}


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def norm_lang(lang: str) -> str:
    key = lang.lower()
    if key not in LANG_ALIASES:
        raise SystemExit(f"unsupported language: {lang}")
    return LANG_ALIASES[key]


def problem_dir(slot: str) -> Path:
    return ROOT / "problems" / slot


def default_source(slot: str, lang: str) -> Path:
    return problem_dir(slot) / DEFAULT_SOURCE[norm_lang(lang)]


def resolve_path(path: str | Path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def read_bytes(path: str | None) -> bytes:
    if path:
        return resolve_path(path).read_bytes()
    return sys.stdin.buffer.read()


def normalize_output(data: bytes | str) -> str:
    if isinstance(data, bytes):
        text = data.decode("utf-8", "replace")
    else:
        text = data
    lines = [line.rstrip() for line in text.strip().splitlines()]
    return "\n".join(lines)


def run_process(
    args: list[str],
    *,
    input_data: bytes = b"",
    timeout: float = 10.0,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
) -> dict[str, object]:
    start = time.perf_counter()
    try:
        proc = subprocess.run(
            args,
            input=input_data,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            cwd=str(cwd or ROOT),
            env=env,
        )
        elapsed = (time.perf_counter() - start) * 1000.0
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "elapsed_ms": elapsed,
            "stdout": proc.stdout.decode("utf-8", "replace"),
            "stderr": proc.stderr.decode("utf-8", "replace"),
            "args": args,
        }
    except subprocess.TimeoutExpired as exc:
        elapsed = (time.perf_counter() - start) * 1000.0
        return {
            "ok": False,
            "returncode": None,
            "elapsed_ms": elapsed,
            "stdout": (exc.stdout or b"").decode("utf-8", "replace"),
            "stderr": (exc.stderr or b"").decode("utf-8", "replace") + f"\nTIMEOUT after {timeout}s",
            "args": args,
        }


def source_hash(source: Path) -> str:
    digest = hashlib.sha1(str(source.resolve()).encode("utf-8")).hexdigest()
    return digest[:12]


def prepare_target(slot: str, lang: str, source: Path, timeout: float = 20.0) -> tuple[list[str], dict[str, object] | None]:
    lang = norm_lang(lang)
    source = source.resolve()
    if not source.exists():
        raise SystemExit(f"source not found: {source}")

    build_dir = BUILD_ROOT / slot / f"{lang}-{source_hash(source)}-{os.getpid()}"
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)

    if lang == "c":
        exe = build_dir / "main"
        cmd = [
            os.environ.get("CC", "clang"),
            "-O2",
            "-pipe",
            "-std=c17",
            "-DONLINE_JUDGE",
            str(source),
            "-o",
            str(exe),
        ]
        res = run_process(cmd, timeout=timeout)
        return [str(exe)], res

    if lang == "cpp":
        exe = build_dir / "main"
        cmd = [
            os.environ.get("CXX", "clang++"),
            "-O2",
            "-pipe",
            "-std=c++23",
            "-DONLINE_JUDGE",
            str(source),
            "-o",
            str(exe),
        ]
        res = run_process(cmd, timeout=timeout)
        return [str(exe)], res

    if lang == "java":
        main_java = build_dir / "Main.java"
        shutil.copyfile(source, main_java)
        javac = os.environ.get("JAVAC", "javac")
        java = os.environ.get("JAVA", "java")
        res = run_process([javac, str(main_java)], timeout=timeout)
        return [java, "-cp", str(build_dir), "Main"], res

    if lang == "python":
        return [os.environ.get("PYTHON", sys.executable), str(source)], None

    if lang == "javascript":
        return [os.environ.get("NODE", "node"), str(source)], None

    raise AssertionError(lang)


def run_solution(
    slot: str,
    lang: str,
    source: Path,
    input_data: bytes,
    timeout: float,
) -> tuple[dict[str, object], dict[str, object] | None]:
    command, compile_result = prepare_target(slot, lang, source)
    if compile_result and not compile_result["ok"]:
        return compile_result, compile_result
    return run_process(command, input_data=input_data, timeout=timeout), compile_result


def compare_expected(result: dict[str, object], expected_path: str | None) -> bool:
    if not expected_path:
        return bool(result["ok"])
    expected = resolve_path(expected_path).read_bytes()
    return normalize_output(str(result["stdout"])) == normalize_output(expected)


def cmd_init_problem(args: argparse.Namespace) -> int:
    pdir = problem_dir(args.slot)
    tests = pdir / "tests"
    bench = pdir / "bench"
    for d in (pdir, tests, bench):
        d.mkdir(parents=True, exist_ok=True)

    metadata = {
        "slot": args.slot,
        "leetcode_id": args.leetcode_id,
        "title": args.title,
        "oj_url": args.oj_url,
        "feishu_url": args.feishu_url,
        "leetcode_url": args.leetcode_url,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    meta_path = pdir / "metadata.json"
    if meta_path.exists() and not args.force:
        raise SystemExit(f"{meta_path} exists; pass --force to overwrite")
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    statement = pdir / "statement.md"
    if args.force or not statement.exists():
        statement.write_text(
            f"# {args.slot}: {args.title or 'TODO'}\n\n"
            f"- LeetCode ID: {args.leetcode_id or 'TODO'}\n"
            f"- OJ URL: {args.oj_url or 'TODO'}\n"
            f"- Feishu URL: {args.feishu_url or 'TODO'}\n"
            f"- LeetCode URL: {args.leetcode_url or 'TODO'}\n\n"
            "## Xiaomi OJ Input\n\nTODO\n\n"
            "## Xiaomi OJ Output\n\nTODO\n\n"
            "## Constraints\n\nTODO\n\n"
            "## Samples\n\nStore as `tests/sample.in` and `tests/sample.out`.\n",
            encoding="utf-8",
        )
    (pdir / "submissions.jsonl").touch(exist_ok=True)
    print(json.dumps({"ok": True, "problem_dir": str(pdir)}, ensure_ascii=False))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    lang = norm_lang(args.lang)
    source = resolve_path(args.source) if args.source else default_source(args.slot, lang)
    result, compile_result = run_solution(args.slot, lang, source, read_bytes(args.input), args.timeout)
    passed = compare_expected(result, args.expected)
    if args.json:
        print(json.dumps({"passed": passed, "compile": compile_result, "run": result}, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(str(result["stdout"]))
        if str(result["stderr"]):
            eprint(str(result["stderr"]))
    return 0 if passed else 2


def cmd_bench(args: argparse.Namespace) -> int:
    lang = norm_lang(args.lang)
    source = resolve_path(args.source) if args.source else default_source(args.slot, lang)
    input_data = read_bytes(args.input)
    command, compile_result = prepare_target(args.slot, lang, source)
    if compile_result and not compile_result["ok"]:
        print(json.dumps({"ok": False, "compile": compile_result}, ensure_ascii=False, indent=2))
        return 2

    runs = []
    ok = True
    for _ in range(args.repeat):
        result = run_process(command, input_data=input_data, timeout=args.timeout)
        run_ok = compare_expected(result, args.expected)
        ok = ok and run_ok
        runs.append({
            "ok": run_ok,
            "elapsed_ms": result["elapsed_ms"],
            "returncode": result["returncode"],
            "stderr": result["stderr"],
        })

    times = [float(r["elapsed_ms"]) for r in runs if r["ok"]]
    report = {
        "ok": ok and len(times) == args.repeat,
        "slot": args.slot,
        "lang": lang,
        "source": str(source),
        "repeat": args.repeat,
        "compile": compile_result,
        "best_ms": min(times) if times else None,
        "median_ms": median(times) if times else None,
        "p95_ms": sorted(times)[int(0.95 * (len(times) - 1))] if times else None,
        "runs": runs,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 2


def cmd_fuzz(args: argparse.Namespace) -> int:
    fast_cmd, fast_compile = prepare_target(args.slot, norm_lang(args.fast_lang), resolve_path(args.fast))
    slow_cmd, slow_compile = prepare_target(args.slot, norm_lang(args.slow_lang), resolve_path(args.slow))
    if fast_compile and not fast_compile["ok"]:
        print(json.dumps({"ok": False, "phase": "compile-fast", "compile": fast_compile}, ensure_ascii=False, indent=2))
        return 2
    if slow_compile and not slow_compile["ok"]:
        print(json.dumps({"ok": False, "phase": "compile-slow", "compile": slow_compile}, ensure_ascii=False, indent=2))
        return 2

    gen_args = shlex.split(args.generator)
    failures = []
    for seed in range(args.start_seed, args.start_seed + args.cases):
        env = os.environ.copy()
        env["XLC_SEED"] = str(seed)
        gen = run_process(gen_args, timeout=args.timeout, env=env)
        if not gen["ok"]:
            failures.append({"seed": seed, "phase": "generator", "result": gen})
            break
        input_data = str(gen["stdout"]).encode("utf-8")
        fast = run_process(fast_cmd, input_data=input_data, timeout=args.timeout)
        slow = run_process(slow_cmd, input_data=input_data, timeout=args.timeout)
        if not fast["ok"] or not slow["ok"] or normalize_output(str(fast["stdout"])) != normalize_output(str(slow["stdout"])):
            failure = {
                "seed": seed,
                "input": str(gen["stdout"]),
                "fast_stdout": fast["stdout"],
                "slow_stdout": slow["stdout"],
                "fast_stderr": fast["stderr"],
                "slow_stderr": slow["stderr"],
            }
            failures.append(failure)
            if args.keep_on_fail:
                fail_path = problem_dir(args.slot) / "tests" / f"fuzz-fail-{seed}.in"
                fail_path.parent.mkdir(parents=True, exist_ok=True)
                fail_path.write_text(str(gen["stdout"]), encoding="utf-8")
                failure["saved_input"] = str(fail_path)
            break

    report = {
        "ok": not failures,
        "slot": args.slot,
        "cases": args.cases,
        "start_seed": args.start_seed,
        "failures": failures,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 2


def cmd_gate(args: argparse.Namespace) -> int:
    checks = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": passed, "detail": detail})

    add("leetcode_accepted", args.leetcode_accepted, "LeetCode must be accepted before Xiaomi OJ")
    add("leetcode_percentile", args.leetcode_percentile >= 99.0, f"{args.leetcode_percentile:.2f}% >= 99.00%")
    add("samples_passed", args.samples_passed, "local samples must pass")
    add("fuzz_passed", args.fuzz_passed, "fuzz or replacement verification must pass")
    add("remaining_submissions", args.remaining_submissions > 0, f"{args.remaining_submissions} remaining today")
    if args.target_ms is not None:
        add("benchmark_target", args.bench_ms <= args.target_ms, f"{args.bench_ms:.3f} ms <= {args.target_ms:.3f} ms")
    else:
        add("benchmark_recorded", args.bench_ms > 0, f"{args.bench_ms:.3f} ms recorded")
    add("user_approved", args.user_approved, "explicit user approval is required for Xiaomi OJ submit")

    ok = all(c["passed"] for c in checks)
    report = {
        "ok": ok,
        "slot": args.slot,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "checks": checks,
    }
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.write_report:
        out = resolve_path(args.write_report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if ok else 2


def cmd_record_submit(args: argparse.Namespace) -> int:
    pdir = problem_dir(args.slot)
    pdir.mkdir(parents=True, exist_ok=True)
    path = pdir / "submissions.jsonl"
    entry = {
        "time": datetime.now(timezone.utc).isoformat(),
        "slot": args.slot,
        "platform": args.platform,
        "language": norm_lang(args.lang),
        "status": args.status,
        "runtime_ms": args.runtime_ms,
        "memory_mb": args.memory_mb,
        "percentile": args.percentile,
        "url": args.url,
        "note": args.note,
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(json.dumps({"ok": True, "path": str(path), "entry": entry}, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="x-leetcode local contest helper")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init-problem", help="create a problem workspace")
    p.add_argument("slot")
    p.add_argument("--leetcode-id", default="")
    p.add_argument("--title", default="")
    p.add_argument("--oj-url", default="")
    p.add_argument("--feishu-url", default="")
    p.add_argument("--leetcode-url", default="")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init_problem)

    p = sub.add_parser("run", help="compile/run a solution")
    p.add_argument("slot")
    p.add_argument("--lang", required=True)
    p.add_argument("--source")
    p.add_argument("--input")
    p.add_argument("--expected")
    p.add_argument("--timeout", type=float, default=10.0)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("bench", help="benchmark a solution repeatedly")
    p.add_argument("slot")
    p.add_argument("--lang", required=True)
    p.add_argument("--source")
    p.add_argument("--input", required=True)
    p.add_argument("--expected")
    p.add_argument("--repeat", type=int, default=10)
    p.add_argument("--timeout", type=float, default=10.0)
    p.set_defaults(func=cmd_bench)

    p = sub.add_parser("fuzz", help="compare fast and slow solutions on generated inputs")
    p.add_argument("slot")
    p.add_argument("--fast-lang", required=True)
    p.add_argument("--fast", required=True)
    p.add_argument("--slow-lang", required=True)
    p.add_argument("--slow", required=True)
    p.add_argument("--generator", required=True)
    p.add_argument("--cases", type=int, default=100)
    p.add_argument("--start-seed", type=int, default=0)
    p.add_argument("--timeout", type=float, default=5.0)
    p.add_argument("--keep-on-fail", action="store_true")
    p.set_defaults(func=cmd_fuzz)

    p = sub.add_parser("gate", help="enforce Xiaomi OJ submission gate")
    p.add_argument("slot")
    p.add_argument("--leetcode-accepted", action="store_true")
    p.add_argument("--leetcode-percentile", type=float, default=0.0)
    p.add_argument("--samples-passed", action="store_true")
    p.add_argument("--fuzz-passed", action="store_true")
    p.add_argument("--bench-ms", type=float, required=True)
    p.add_argument("--target-ms", type=float)
    p.add_argument("--remaining-submissions", type=int, required=True)
    p.add_argument("--user-approved", action="store_true")
    p.add_argument("--write-report")
    p.set_defaults(func=cmd_gate)

    p = sub.add_parser("record-submit", help="append a submission record")
    p.add_argument("slot")
    p.add_argument("--platform", required=True, choices=["leetcode", "xiaomi-oj", "local"])
    p.add_argument("--lang", required=True)
    p.add_argument("--status", required=True)
    p.add_argument("--runtime-ms", type=float)
    p.add_argument("--memory-mb", type=float)
    p.add_argument("--percentile", type=float)
    p.add_argument("--url", default="")
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_record_submit)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
