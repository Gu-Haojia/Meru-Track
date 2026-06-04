# Contributing

MeruTrack is intentionally small. Keep changes focused, tested, and friendly to command-line use.

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Checks

```bash
.venv/bin/python -m pytest -q
```

## Guidelines

- Do not call Mercari's live API in unit tests. Inject a fake search client instead.
- Keep network code in `client.py` and monitoring behavior in `monitoring.py`.
- Preserve `python monitor.py ...` compatibility unless a breaking change is documented.
- Keep generated files, caches, and virtual environments out of commits.
