---
name: repro-not-mirror
description: Enforce reproduction-test discipline by comparing baseline vs. patched test receipts — confirming a new repro test FAILED on the unmodified baseline and PASSED after the patch, while existing collected test count did not drop and skipped count did not rise.
---

# repro-not-mirror

A post-hoc test written to match your own patch is a **mirror test** — it passes the bug right along with the fix.

## Rules

1. **Fail-then-pass:** A new reproduction test must **fail** on the unmodified baseline and **pass** after the patch. *(Note: a repro test is a progress signal, not a complete `contract-adequate` oracle.)*
2. **No silent test weakening:** Existing `collected` count must not decrease and `skipped` count must not increase without explicit human approval.

## CLI Helper (Python 3.9+ stdlib)

```bash
python3 <skill_dir>/scripts/repro_not_mirror.py verify baseline.json patched.json
```
