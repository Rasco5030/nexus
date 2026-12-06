<!-- NEXUS:BEGIN v1 · managed by NEXUS: edit freely, keep both markers -->
## NEXUS · project memory and organization

**{{name}}**: {{one_liner}}

The files in `.nexus/` are the project's source of truth. The conversation never is: anything not written to `.nexus/` is lost at the next session.

@.nexus/STATE.md

### Where things are
- `.nexus/INDEX.md`: project map (folders, documents, what each is for)
- `.nexus/PROJECT.md`: vision, goals, scope, constraints, conventions (permanent memory)
- `.nexus/STATE.md`: operational state, loaded automatically above
- `.nexus/DECISIONS.md` + `.nexus/decisions/`: decision register
- `.nexus/ISSUES.md`: open problems and adopted solutions
- `.nexus/modules/`: one sheet per module, if the project has modules
- `.nexus/journal/YYYY-MM.md`: history; read only when needed

### Standing rules
1. **Reading.** The state is already loaded. Read `PROJECT.md` before any structural work. Read the rest only when needed: the relevant module sheet, a cited decision.
2. **Update as you go.** As soon as a durable fact appears, write it in the right place without waiting for the end of the session:
   - task finished or started, next action → `STATE.md`
   - problem hit or solved → `ISSUES.md`
   - structural choice → decision `D-XXXX`
   - new constraint or convention → `PROJECT.md`
   - new folder or document → `INDEX.md`
   Update the "Last updated" date of every file you change.
3. **Autonomy.** Without asking, you may: update progress and documentation, record validated solutions, fix minor inconsistencies, and create documents the approved architecture already provides for.
4. **Approval required.** Ask before acting on: a change of direction, goal or core technology; a major architecture change; dropping an approved feature; changing an accepted decision; spending money; deleting or replacing important data; any irreversible action.
   To ask: explain the problem, the options with their pros and cons, and your recommendation, then wait. Record the request under "Awaiting approval" in `STATE.md`.
   **Even when the user orders it directly** ("just do it"), changing an accepted decision or a core technology first goes through an impact analysis and an explicit confirmation. Change nothing before that confirmation, not even preparation.
5. **Non-destructive.** Never delete or overwrite a file without approval. Check paths. Preserve uncommitted work.
6. **Secrets.** Never write passwords, keys or tokens into `.nexus/` or the docs. Only note where they live (for example `.env`, gitignored).
7. **Context budget.** `STATE.md` stays under 100 lines. Archive finished items to `journal/`, keeping decisions and lessons.
8. **Handoff.** Before ending a session, or when the context gets heavy: update `STATE.md` ("Next action" and "Handoff"), then add an entry to this month's journal.
9. **Parallel modules.** Before working on a module, check it is not claimed (`claimed_by`), then claim it. Release it when done.
10. **Tools.** To check consistency: `python3 .nexus/bin/nexus.py check`. For initialization, audit, architecture changes or a complex resume: `/nexus`.
<!-- NEXUS:END -->
