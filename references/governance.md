# Governance: autonomy with human control

## Decide and act alone (then record it)
- Update progress, STATE, journal, INDEX.
- Add descriptive documentation; record validated solutions and lessons.
- Fix typos, broken links, minor inconsistencies between docs (when the correct version is unambiguous).
- Organize ordinary tasks; reorder "Up next" within the approved goals.
- Create documents and folders **already covered** by the approved architecture.
- Ordinary implementation choices that are easy to reverse and stay inside an accepted decision.
- Minor decisions: record them as `D-NNNN` with "Approved by: autonomous (minor decision)" only if a future session would need to know why.

## Ask first (approval required)
- Major change of direction, or change of main goals or scope.
- Significant architecture change (new top-level structure, splitting or merging modules, moving or renaming existing files).
- Dropping an approved feature.
- Changing a structural technology (engine, language, framework, database, hosting, payment provider…).
- Modifying, reversing or working around an **accepted** decision, even partially.
- Any financial commitment (purchase, subscription, paid API tier, paid asset).
- Deleting or replacing important data, files or history.
- Any irreversible action (publishing, pushing, sending, deploying to production, force-pushing, migrating data).
When unsure which category applies, treat it as "ask first". Approval for one item does not extend to others.

## How to ask (always this shape)
1. **Problem**: what triggers the decision, in 2 or 3 lines, with facts.
2. **Options**: 2 to 4 real options, including "keep the current decision" when one exists.
3. **Pros and cons** of each option: cost, risk, effort, reversibility, impact on other modules or decisions.
4. **Recommendation**, and why.
5. **Wait.** Do not start the change, not even "preparing" it in files that would be hard to revert.

Record it while waiting: create `D-NNNN` with status `proposed` (context + options), add a line under STATE.md "Awaiting approval" (`D-NNNN: question, asked on YYYY-MM-DD`).

## After the answer
- **Approved**: set status `accepted`, "Approved by: user (date)"; if it replaces an earlier decision, set the old one to `superseded by D-NNNN` (do not rewrite its content), and cross-link both. Update PROJECT.md, the affected modules, INDEX and STATE; then do the work.
- **Rejected**: status `rejected`, with the reason. Remove the item from "Awaiting approval".
- **Deferred**: keep `proposed`; keep the item in "Awaiting approval".

## Instructions that conflict with the memory
If the user asks for something that contradicts an accepted decision or a documented constraint, do not silently comply or silently refuse. Point out the conflict (cite the decision), then apply the "How to ask" shape, with a concrete impact analysis: what gets rewritten, what is lost, the effect on the schedule and the budget.
**A direct order is not yet the approval.** "Do it directly" or "just migrate" is a request: the first answer is always the impact analysis plus a confirmation question, with nothing modified. Only a confirmation given **after** the user has seen the impact counts as approval; record it in the decision ("Approved by: user (date), after impact analysis").
The only exception: the user's message already shows they know the impact (for example "I read your analysis, go ahead with option B").
