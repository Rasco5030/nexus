# Init and Adopt

Goal: go from a project idea (or an existing folder) to an organized project whose own files keep every future session on track.
Four stages: **A. Understand → B. Analyze → C. Design → D. Initialize.** Do not skip A. Do not create anything before the approval at the end of C.

## A. Understand

Extract everything you can from what the user already said. Then fill the gaps that would **change the structure**:

| Dimension | Examples of what matters |
|---|---|
| Nature and final goal | What exists when the project is "done"? Who uses it? |
| Horizon | Short-, medium- and long-term vision; prototype vs product |
| Deliverables / features | The must-haves, the nice-to-haves |
| Constraints | Budget, deadline, platform, legal, solo vs team |
| Resources | Available technologies, tools, skills, existing assets |
| Limits | Known technical risks, unknowns |

Rules:
- Ask **one grouped round** of at most 5 to 7 questions, each with a proposed default ("If you have no preference, I'll assume X").
  With the AskUserQuestion tool available, use it for closed choices.
- Do not ask what you can decide reasonably yourself, or what can wait until later.
- If the user says "decide for me", decide, and record every assumption as such in PROJECT.md.

## B. Analyze

Produce, for yourself first, then summarized for the user:
- **Domains and sub-domains** of work (for example design, code, content, marketing, legal…).
- **Modules**: only independent units with a clear contract. Rule of thumb: a module is worth it if it has its own spec, its own validation criteria, and could be worked on in a separate session. Small project → zero or two to three modules. See [modules.md](modules.md).
- **Dependencies** (technical and functional) and the critical path.
- **Risks and likely blockers**, with mitigations.
- **Priorities**: what to do first to reduce risk or validate the idea fastest.
- **Improvements**: where the user's plan can be made better (scope cut, cheaper tool, de-risking prototype). Argue briefly; the user decides.

## C. Design the architecture

Build a structure that is logical, readable, scalable and maintainable, easy for a human to browse and for an AI to use.
Use [architecture-patterns.md](architecture-patterns.md) as inspiration only.

Fixed part (created by the tool): `.nexus/` (INDEX, PROJECT, STATE, DECISIONS + decisions/, ISSUES, modules/, journal/, bin/), plus the NEXUS block in `CLAUDE.md` and the hooks in `.claude/settings.json`.

Adaptive part (your design): the domain folders, the reference documents (specs, design docs, plans), resources, deliverables, and code layout.
For each folder: one line of purpose. For each document: its function and when it gets read.
Avoid: empty placeholder folders "for later", duplicated information between documents, depth beyond 3 levels without need, one giant doc.

**Present for approval** (concise):
1. Your understanding in 3 to 5 lines, plus the assumptions you made.
2. Analysis: domains, modules (if any) with dependencies, top risks, priorities, your improvement proposals.
3. The proposed tree, with one-line purposes.
4. The first 3 to 5 steps of the roadmap.
5. The structural decisions you will record (for example engine, stack, business model), each with its alternative.
6. One question: enable the end-of-turn reminder (`--stop-check`)? It nudges you to update STATE when files changed and STATE did not, which is the main safeguard when sessions end without a handoff. Recommend it for git projects.
Then **wait** for approval or changes. Small, obvious projects can be presented and approved in one exchange.

## D. Initialize (after approval)

1. Scaffold the core:
   `python3 "${CLAUDE_SKILL_DIR}/scripts/nexus.py" init --root <project> --name "<Name>" --lang <fr|en> --one-liner "<one line>"`
   Add `--stop-check` if the user accepted the end-of-turn reminder in C (see continuity.md § Hooks). If not a git repo, propose `git init` (the user decides).
2. Create the approved domain folders and documents. Each document has a title, a "Last updated" line, a status if relevant, and real content: no lorem, no empty shells. A folder with nothing to put in it yet gets no file; it is listed in INDEX.md as "planned" instead.
3. Fill `.nexus/PROJECT.md` from stages A and B (mark assumptions), `.nexus/INDEX.md` (tree with purposes, module table), and `.nexus/STATE.md` (phase, concrete next action, prioritized roadmap, "Recently done").
4. Record the structural decisions validated in C as `D-0001…` (status `accepted`, "Approved by: user (date)"), one file each from `decisions/_TEMPLATE.md`, plus one row each in DECISIONS.md.
5. Modules, if any: one sheet each from `modules/_TEMPLATE.md`, with `depends_on`, `provides` and `requires` filled in.
6. Edit the CLAUDE.md block only to add **project-specific** standing rules (for example "build with `npm run dev`", "assets go in `assets/raw` first"). Keep it short.
7. Run `nexus.py check` until it reports 0 errors. Add a first journal entry `.nexus/journal/YYYY-MM.md`.
8. If git is used, propose a first commit (do not commit without the user's go-ahead unless they already gave it).
9. Report: the tree created, what is automatic (the CLAUDE.md import, the hooks), what is manual (workspace trust prompt for hooks; see continuity.md), and the next action.

## Adopt (existing project)

**Audit before any change.** Never restructure what works.

1. Survey read-only: tree (ignore `node_modules`, build outputs, `.git`), README and docs, existing CLAUDE.md / `.claude/` / rules, conventions (naming, tests, git history: `git log --oneline -20`), current state (`git status`), TODOs.
2. Summarize to the user: what the project is, how it is organized, what documentation exists, gaps and inconsistencies found, and what NEXUS would add.
3. Map existing documents into NEXUS **by reference instead of duplication**: for example PROJECT.md links to the existing `docs/vision.md` instead of copying it. An existing ADR folder stays the decision store: DECISIONS.md indexes it with links, or the project keeps its own scheme and DECISIONS.md says where it lives.
4. Propose what to add and what (if anything) to move, with reasons. Moving or renaming existing files requires explicit approval.
5. After approval: run `init` (it appends to the existing CLAUDE.md, merges settings, backs up both), fill the core files from the audit, and record "D-0001 Adopt NEXUS" with what was kept as is.
6. Verify that nothing pre-existing changed except the two files the tool reports (`git status` / `git diff --stat`), then run `check`.
