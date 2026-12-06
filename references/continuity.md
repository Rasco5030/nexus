# Continuity: resume, handoff, compaction, hooks

## What loads automatically in a NEXUS project (no skill needed)

| Mechanism | What it does | Condition |
|---|---|---|
| `CLAUDE.md` NEXUS block | Standing rules + `@.nexus/STATE.md` import, so the state is in context from the first message | Always (native). Re-read from disk after compaction |
| `SessionStart` hook → `nexus.py hook session-start` | Short dynamic pulse: STATE age, git status, pending approvals, module claims, staleness warning; after compaction, a re-orientation note | Hooks run only once the folder's workspace trust is accepted (interactive) or always in `-p` mode |
| `PreCompact` hook → `nexus.py hook pre-compact` | Tells the compaction summary what to preserve (task in progress, unsaved facts, pending approvals) and to list what is NOT YET SAVED to `.nexus/` | Same as above |
| `Stop` hook (opt-in, `init --stop-check`) | If files changed after STATE.md's last update, blocks the end of the turn **once per batch of changes** and asks Claude to update STATE or say no update is needed | Git repository only |

Limits, stated honestly:
- Hooks cannot write the memory themselves; only Claude can summarize work. The hooks inform and nudge.
- The STATE import is loaded at session start: edits made during the session are visible because Claude made them, but another parallel session's edits are not seen until the file is re-read.
- No hook fires when a session is simply closed mid-work (a SessionEnd hook could run a script, but it cannot ask Claude to write a summary). Handoff discipline (below) covers this, and the next session's pulse flags a stale STATE.

## Resume (new conversation, after a break, or `/nexus resume`)

1. The state is already loaded. Read the pulse (git and staleness warnings) and the STATE "Handoff" section.
2. If STATE is stale (older than the last commit, commits since STATE was last committed, or uncommitted changes it does not mention): reconcile first. Read `git log` since the STATE date and `git status`, update STATE, say what you reconciled.
3. Read `PROJECT.md` if the next action is structural; read the relevant module sheet if the work is in a module.
4. Check "Awaiting approval": do not act on pending items; remind the user if still undecided.
5. Tell the user in 3 to 5 lines: where we are, what was last done, the next concrete action, and pending approvals. Then continue (or ask, if the next action needs a decision).

Do not re-read the whole journal or every document. Load only what the next action needs.

## Handoff (end of session, context getting heavy, or `/nexus handoff`)

1. STATE.md:
   - "Recently done": completed items, dated.
   - "In progress": what is half-done, exact sub-step, files involved.
   - "Next action": **one concrete, executable action** (for example "Implement the jump buffer in `src/player/movement.gd` (spec: modules/player.md §Controls)", not "keep going").
   - "Handoff": traps, unverified assumptions, commands to run, anything the next session must know in the first minute.
   - "Last verified progress": what was actually verified, and how.
2. ISSUES / decisions / PROJECT / modules: anything still only in the conversation.
3. Journal entry for the session (memory.md format).
4. Release module claims you hold (clear `claimed_by`), unless you intend to continue.
5. Run `check`. Propose a commit if git is used and the user wants commits.
6. Say plainly what was saved and where.

When the context is heavy (long session, many large files read), do a handoff **before** auto-compaction, then continue or suggest a fresh session: a new session that loads the state from files is cleaner than a compacted one.

## After compaction (SessionStart source = compact)

The summary may be lossy. Look for the "NOT YET SAVED TO .nexus/" section the PreCompact hook asked for, write those items to the right files **first**, then continue the task.

## Hooks: installation, verification, troubleshooting

- Installed by `init` into `<project>/.claude/settings.json` (merged; existing hooks kept; the file is backed up first). The commands call `<project>/.nexus/bin/nexus.py`, a copy of the CLI, so the project works even if the skill is removed or the repo is cloned on another machine (python3 required).
- **Manual step:** in an interactive session, Claude Code runs project hooks only after the folder's workspace trust dialog is accepted. Tell the user.
- Verify: `echo '{"source":"startup"}' | python3 .nexus/bin/nexus.py hook session-start` prints the pulse JSON. With `NEXUS_DEBUG=1`, each hook call is logged to `.nexus/.cache/hooks.log`.
- Disable: remove the NEXUS entries from `.claude/settings.json` (the CLAUDE.md import keeps working without hooks).
- Upgrade the project CLI after updating the skill: re-run `init` with the same `--name` (existing docs and block are kept; only the CLI is refreshed). Use `--refresh-block` to also replace the CLAUDE.md block (backed up first).
