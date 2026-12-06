# Examples

`freelance-invoicing-app/` is the unedited output of end-to-end scenario B: Claude Code initializing, through `/nexus`, a SaaS for freelancers (React + FastAPI + PostgreSQL) from a five-line brief, written in French.
`.nexus/bin/nexus.py` is left out to avoid duplicating `scripts/nexus.py`, and so is `.claude/settings.json`. Without hooks to run it, `check` reports the missing copy as a warning, not an error, so the example passes. A real project gets both from `init`. `tests/test_nexus.py` runs `check` on every example to keep it that way.
