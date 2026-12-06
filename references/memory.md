# Memory: what goes where, and when

## Three layers + transmission

| Layer | File(s) | Changes | Loaded |
|---|---|---|---|
| Permanent | `PROJECT.md`, `decisions/`, module contracts, INDEX.md | rarely, deliberately | on demand |
| Operational | `STATE.md` | constantly | **every session** (imported by CLAUDE.md) |
| History | `journal/YYYY-MM.md`, solved part of ISSUES.md, superseded decisions | append-only | on demand (search with grep) |
| Transmission | STATE.md "Next action" + "Handoff", CLAUDE.md block, SessionStart hook | each session end | every session |

Claude Code's own **auto memory** (`~/.claude/projects/.../memory/`) is personal and machine-local: use it for preferences about the user, never for project facts. Project facts go in `.nexus/` so they travel with the repo.
**Compaction** is not memory: it is a lossy summary of the conversation. Only what is in files is safe.

## Routing table (update as soon as it is true)

| Event | Write to | Notes |
|---|---|---|
| Task started / finished, priority changed | STATE.md | Finished items go to "Recently done" (max ~8), older ones to the journal |
| Work verified (tests pass, build runs, reviewed) | STATE.md "Last verified progress" | Say how it was verified. Unverified ≠ done |
| Problem hit | ISSUES.md "Open" (I-NNN) | Symptom, severity, leads |
| Problem solved | ISSUES.md "Solved" | Cause, adopted solution, abandoned approaches, lesson |
| Structural choice (tech, architecture, scope, business) | decisions/D-NNNN + DECISIONS.md row | If it needs approval: status `proposed` + STATE "Awaiting approval" |
| New constraint, convention, goal nuance | PROJECT.md | If it contradicts an accepted decision → governance |
| New folder / reference doc | INDEX.md | Purpose in one line |
| Module progress / contract change | modules/<id>.md | Breaking contract change: bump the major version in `provides`, then check consumers |
| Session ends / context heavy | STATE "Handoff" + journal entry | See continuity.md |
| User states a lasting preference about the project | PROJECT.md "Conventions" | Not only in the chat |

Do not wait for the end of the session. A good rhythm: update after each completed unit of work, each decision, each solved problem.
Do not update for trivia (typo fix, exploratory read). Prefer one concise line to a paragraph.

## Writing rules

- Every document: H1 title, `_Last updated: YYYY-MM-DD_` line (plus `Status:` where relevant). Update the date when content changes.
- IDs: decisions `D-0001` (4 digits), issues `I-001`. Before creating one, read the register to take the next free number. In parallel sessions, re-read just before writing.
- Cross-reference with relative links (`[D-0003](decisions/D-0003-engine.md)`) instead of repeating content.
- One fact, one place. If you notice a duplicate, keep the canonical place and replace the other with a link.
- Dates absolute (2026-12-05), never "yesterday".
- Facts vs assumptions: mark assumptions explicitly ("Assumption:").

## Journal format (`journal/YYYY-MM.md`, newest at the bottom)

```markdown
## 2026-12-05 · short session title
- Done: …
- Verified: … (how)
- Decisions: D-0004 (accepted)
- Issues: I-007 opened, I-005 solved
- Next: …
```

## Archiving (keeps the daily docs light)

- STATE.md over ~100 lines → move older "Recently done" and stale notes into the current month's journal under "Archived from STATE".
- ISSUES.md over 20 solved → move the oldest solved items to `journal/issues-archive.md` (keep the lessons).
- Superseded decisions stay in `decisions/` (history), marked `superseded by D-XXXX`.
- Never delete history. Archiving moves; it does not drop information.

Run `python3 .nexus/bin/nexus.py check` after structural edits.
