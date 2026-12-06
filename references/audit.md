# Audit: consistency check

Goal: find where the memory, the modules and the actual project disagree, then fix what you can alone and escalate the rest.
An audit is read-mostly: report first, then fix within your autonomy (governance.md).

## 1. Mechanical pass
Run `python3 .nexus/bin/nexus.py check --json`. Every error is a finding.

## 2. Memory vs reality
- STATE "Recently done" / "In progress" vs `git log` and actual files: claimed-done work that does not exist, done work not recorded.
- INDEX tree vs the real tree: folders missing from INDEX, INDEX entries that no longer exist.
- "Last verified progress": is the claim still true? (Run the tests or build if cheap and safe.)
- PROJECT constraints vs what is actually used (for example "no paid services" while a paid API key is referenced).

## 3. Decisions vs reality
For each `accepted` decision: is the project still consistent with it? A contradiction means either the decision was silently broken (escalate) or reality changed and a new decision is needed (propose).

## 4. Modules vs each other (semantic)
For each pair of modules linked by `depends_on` / `requires`, and for modules sharing a domain:
- Compare the provider's contract with how the consumer describes and uses it: names, units, formats, value ranges, rules, numbers, terminology.
- Look for duplicated responsibilities (two modules doing the same thing) and orphan responsibilities (needed by the vision, owned by nobody).
- Look for contradictory assumptions written in different sheets (for example "currency is an integer number of coins" vs "prices have two decimals").
Read the sheets and the files they point to; quote the conflicting lines with their paths.

## 5. Report
Group findings by severity:
- **Blocking**: contradictions that will break work (contract mismatch, broken accepted decision).
- **To fix**: drift and gaps (stale STATE, missing INDEX entries, undocumented work).
- **Suggestions**: structure or process improvements.
For each finding: where (file:section), evidence, proposed fix, and whether you can fix it alone or it needs approval.

## 6. Fix and record
- Fix the autonomous items, then run `check` again.
- For each approval item: open an ISSUES entry and a `proposed` decision, and add the question to STATE "Awaiting approval".
- Journal entry: "Audit YYYY-MM-DD: N findings, M fixed, K awaiting approval."
