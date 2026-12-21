#!/usr/bin/env python3
'''Compare baseline vs. patched test receipts to reject mirror tests and silent test weakening.'''
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List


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
    args = parser.parse_args(argv)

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
