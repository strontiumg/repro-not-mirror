#!/usr/bin/env python3
"""Compare baseline vs. patched test receipts (or parse unittest/pytest logs) to reject mirror tests."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List


def parse_test_log(text: str, *, repro_name: str | None = None) -> Dict[str, Any]:
    """Extract collected/passed/failed/skipped counts from unittest or pytest output."""
    collected = 0
    passed = 0
    failed = 0
    skipped = 0

    # unittest format: "Ran 12 tests in 0.01s" + "FAILED (failures=1, errors=1, skipped=2)" / "OK (skipped=1)"
    ut_ran = re.search(r"Ran\s+(\d+)\s+tests?\s+in", text)
    if ut_ran:
        collected = int(ut_ran.group(1))
        m_fail = re.search(r"failures=(\d+)", text)
        m_err = re.search(r"errors=(\d+)", text)
        m_skip = re.search(r"skipped=(\d+)", text)
        failed = (int(m_fail.group(1)) if m_fail else 0) + (int(m_err.group(1)) if m_err else 0)
        skipped = int(m_skip.group(1)) if m_skip else 0
        passed = max(0, collected - failed - skipped)
    else:
        # pytest summary format: "=== 10 passed, 1 failed, 2 skipped in 0.42s ==="
        m_col = re.search(r"collected\s+(\d+)\s+items?", text)
        m_p = re.search(r"(\d+)\s+passed", text)
        m_f = re.search(r"(\d+)\s+failed", text)
        m_e = re.search(r"(\d+)\s+errors?", text)
        m_s = re.search(r"(\d+)\s+skipped", text)
        passed = int(m_p.group(1)) if m_p else 0
        failed = (int(m_f.group(1)) if m_f else 0) + (int(m_e.group(1)) if m_e else 0)
        skipped = int(m_s.group(1)) if m_s else 0
        collected = int(m_col.group(1)) if m_col else (passed + failed + skipped)

    repro_status = "unknown"
    if repro_name:
        if re.search(rf"(?:FAIL|ERROR):\s+.*{re.escape(repro_name)}|{re.escape(repro_name)}.*(?:FAIL|ERROR)", text):
            repro_status = "fail"
        elif re.search(rf"{re.escape(repro_name)}.*(?:ok|PASSED)|PASSED.*{re.escape(repro_name)}", text):
            repro_status = "pass"
    elif failed > 0:
        repro_status = "fail"
    elif collected > 0 and failed == 0:
        repro_status = "pass"

    return {
        "collected": collected,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "repro_status": repro_status,
    }


def verify(baseline: Dict[str, Any], patched: Dict[str, Any]) -> Dict[str, Any]:
    errors: List[str] = []
    b_col = int(baseline.get("collected", 0))
    p_col = int(patched.get("collected", 0))
    b_skip = int(baseline.get("skipped", 0))
    p_skip = int(patched.get("skipped", 0))
    repro_before = str(baseline.get("repro_status", "")).lower()
    repro_after = str(patched.get("repro_status", "")).lower()

    if p_col < b_col:
        errors.append(f"collected test count dropped: {b_col} -> {p_col}")
    if p_skip > b_skip:
        errors.append(f"skipped test count increased: {b_skip} -> {p_skip}")
    if repro_before != "fail":
        errors.append(f"repro test did not fail on unmodified baseline (got {repro_before!r}; possible mirror test)")
    if repro_after != "pass":
        errors.append(f"repro test did not pass after patch (got {repro_after!r})")
    if int(patched.get("failed", 0)) > 0:
        errors.append(f"patched run still has {patched.get('failed')} failing test(s)")

    return {
        "ok": not errors,
        "collected_delta": p_col - b_col,
        "skipped_delta": p_skip - b_skip,
        "errors": errors,
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("verify", help="Compare baseline.json and patched.json receipts.")
    p.add_argument("baseline", type=Path)
    p.add_argument("patched", type=Path)

    pl = sub.add_parser("parse-log", help="Parse unittest/pytest log into a receipt JSON.")
    pl.add_argument("log", help="Log file path or '-' for stdin.")
    pl.add_argument("--repro-name", default=None)

    args = parser.parse_args(argv)
    if args.cmd == "parse-log":
        raw = sys.stdin.read() if args.log == "-" else Path(args.log).read_text(encoding="utf-8", errors="replace")
        print(json.dumps(parse_test_log(raw, repro_name=args.repro_name), indent=2))
        return 0

    try:
        b = json.loads(args.baseline.read_text(encoding="utf-8"))
        pt = json.loads(args.patched.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    res = verify(b, pt)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
