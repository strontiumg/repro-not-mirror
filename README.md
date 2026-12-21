# repro-not-mirror

Agent Skill + zero-dependency Python 3.9+ comparator checking baseline vs. patched test receipts to catch mirror tests, dropped tests, and added skips.

## Install

```bash
git clone https://github.com/strontiumg/repro-not-mirror
cd repro-not-mirror
./install.sh
```

## Quick Use

```bash
python3 scripts/repro_not_mirror.py verify baseline.json patched.json
python3 -m unittest discover -s tests
```

## License

MIT
