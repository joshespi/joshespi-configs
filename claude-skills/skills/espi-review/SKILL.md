---
name: espi-review
description: The user's review process for current changes. Runs /simplify, then /caveman-review, Matt Pocock's standards/spec code-review, and /security-review, and fixes the worthwhile nits, then checks test coverage of the changed code, applying small test fixes. Big refactors and test overhauls get parked in plan files for separate sessions. Asks the user about judgement calls throughout. Trigger on "/espi-review", "espi review", or "run my review process".
---

# espi-review

Four phases, in order: simplify, reviews, fix nits, test coverage. Do not skip ahead or reorder. Talk caveman high throughout (see Output style).

## Hard rules

- Follow the Shared rules below.
- ALWAYS ask the user (AskUserQuestion) on judgement calls, except fixes that Default yes covers. Never silently decide scope, skip a finding, or pick between reasonable approaches. Batch related questions into one prompt.
- Every change you propose or discuss gets a door label (see Doors). A one-way door is never applied without the user's yes, after you've stated its blast radius.
- NEVER commit, push, stage, tag, or touch GitHub. Leave changes in the working tree. When done, suggest `/espi-commit`.
- Review the current diff (working tree vs. default branch/HEAD) unless the user names a different target.
- Sub-agents: break the work into tasks and hand them to sub-agents wherever that helps (parallel reviews, coverage checks, test writing, plan-file lookups). Pick whichever model fits each task best: a cheaper one (Haiku, Sonnet) for lookups and mechanical edits, the main model for judgement-heavy work. Every brief is self-contained and carries these hard rules. Verify each result yourself before acting on it, and judgement calls still go to the user.
- If there is no diff to review (repo has no commits so no HEAD, everything is untracked, or the diff is empty), do NOT ask for a scope. Assume the user wants the ENTIRE codebase reviewed: all tracked and untracked source files, excluding gitignored files, dependencies, build output, and lockfiles. Say in one line that you're reviewing the whole codebase, then proceed. Pass that file set explicitly to `simplify` and `caveman-review` in place of a diff, and use it as the coverage target in Phase 4.

## Shared rules

Other espi skills read this section, so keep its name.

- **Default yes**: a worthwhile two-way fix that makes the code more correct, cleaner, faster, safer, or DRYer is pre-approved. Apply it and list it in the summary. Ask only about one-way doors, real judgement calls, and major user behavior changes (anything that changes what a user sees or does). Always call out major user behavior changes, even once approved.
- **Explain simply**: when asking or summarizing, use plain words and short sentences. Say what changes and why it matters, not how the code works. One line per item. Caveman still applies, but clarity beats brevity.
- **Sub-agent size**: keep each sub-agent under ~150k tokens. Split big tasks, and put the limit in the brief. A little over is fine; well over is not.

## Phase 1: Simplify

1. Invoke the `simplify` skill on the current changes.
2. While it runs, sort what comes up into two buckets:
   - **Do now**: small, local cleanups. Apply them.
   - **Needs its own session**: major refactors (touches many files, changes architecture or public APIs, needs design or sequencing, risky without scoping). Do NOT attempt these.
3. For anything ambiguous between the buckets, or any cleanup that changes behavior or API shape, ask the user before applying. A one-way door is never "Do now" without asking; include its blast radius in the question.
4. If the "own session" bucket is non-empty, write a plan file (see below). If it's empty, skip the file and say nothing about it.

## Plan files

Used for both refactors (Phases 1 and 3) and test overhauls (Phase 4).

- Location: always `docs/plans/`. espi-work-plan reads this section, so keep its name.
- Finding existing plan files: search the whole repo, gitignored files included (skip `.git/` and dependency folders), for the header line below. Plan files have lived in other folders before (`docs/refactors/`, `plans/`, others). Any found outside `docs/plans/` → offer to migrate them there, and to remove `.gitignore` lines that only existed to hide the old folder.
- One file per kind per review run: refactors in one (e.g. `refactor-<topic>.md`), test work in another (e.g. `tests-<topic>.md`). One section per item.
- Write it so a fresh session with no context can pick it up. Each section:
  - **Title**
  - **Why**: the problem, in a sentence or two
  - **Where**: files/functions, with paths
  - **Proposed approach**: rough shape, not a full design
  - **Door**: one-way or two-way (see Doors). One-way → add the blast radius.
  - **Risks / open questions**
  - **Suggested scope**: what is in and out
- Test plan sections also list the untested behaviors/cases to cover and the test command to verify.
- Spec plan (`spec-<topic>.md`, Phase 2, only on the user's yes): what the repo does as far as the code shows, where the spec should live, what it should cover (behaviors, inputs/outputs, constraints, out of scope), sources to draw from (README, issues, tests, commit history), and open questions only the user can answer.
- Plan files are temporary. Start each one with this line so the session that picks it up knows: `> Delete this file once every section below is done (or moved elsewhere). Remove a section as soon as it's completed.`
- Before writing a new plan file, find existing ones (see above). If a plan's work is already done in the code, tell the user and offer to delete it. Never leave a finished plan file behind.
- Tell the user the file path, and that they can start a new session with it as the brief. Do not start that session yourself.

## Doors

How hard a change is to revert. Other espi skills read this section, so keep its name.

- **Two-way door**: cheap to undo. A `git revert` puts things back and nothing outside the repo noticed. Internal refactors, renames inside the codebase, tests, UI copy, code behind a flag that's off.
- **One-way door**: hard or impossible to undo once it ships or runs. Migrations that drop or rewrite data, data deletes, changes to a public API, event, or file format that others consume, stored data in a new shape, auth/permission changes, anything sent outside (emails, webhooks, published packages, tags), removing something other repos or users depend on.
- Label each change when you propose, triage, or ask about it: `[2-way]` or `[1-way]`. Two-way → keep moving, no extra talk.
- One-way → before asking whether to continue, give its **blast radius** in a few lines:
  - **Hits**: who or what is affected (users, services, data, other repos), and how much
  - **Worst case**: what breaks if it's wrong, and how you'd notice
  - **Way back**: partial undo, backup, or none
  - **Make it two-way?**: a cheaper reversible route if there is one (flag, expand/contract migration, keep the old field, staged rollout)
- Then recommend one: go ahead, make it two-way first, or park it in a plan file.
- Unsure which door → treat as one-way.

## Phase 2: Reviews

Only after Phase 1 is finished. All three reviews see the current diff, which now includes the simplify changes.

1. **Caveman review**: invoke `caveman-review`. It catches bugs, risks, and nits line by line.
2. **Standards + spec review**: invoke `mattpocock-skills:code-review`. It checks the diff against the repo's documented standards (plus Fowler smell baseline) and against the originating issue/spec, in parallel sub-agents.
   - Fixed point: the merge-base with the default branch (or `HEAD` for uncommitted-only work). Don't ask for it unless neither resolves. In whole-codebase mode (no diff), skip this review and say so in one line.
   - If no spec is found, ask the user once where it is; if there isn't one, let it skip the Spec axis, and in the same question offer to write a spec plan file (see Plan files) so a later session can create the repo's spec.
   - If the skill is not installed, say so in one line and continue with the other reviews.
3. **Security review**: invoke `security-review`. It checks the pending changes for vulnerabilities (injection, auth/permission gaps, secrets, unsafe input handling, etc.).
   - In whole-codebase mode (no diff), pass the file set from Hard rules explicitly in place of the pending changes.
   - If the skill is not installed, say so in one line and continue with the other reviews.
4. Show the caveman findings as-is (one line each: location, problem, fix), then the `## Standards` and `## Spec` sections, then a `## Security` section (full sentences, see Output style). Drop findings that duplicate an earlier line; if a caveman line is a security issue, keep it under Security instead.
5. Do not fix anything yet.

## Phase 3: Fix nits

1. Triage the findings from all three reviews into:
   - **Worthwhile**: real improvements that are cheap and safe.
   - **Skip**: subjective, churny, or not worth the diff noise.
   - **Bigger than a nit**: belongs in the refactor plan file (append to it, or create it per the rules above).
2. Tag each item `[2-way]` or `[1-way]`; one-way items carry their blast radius. Apply Default-yes items. Ask the user about the rest, especially anything in Skip, and let them move items between buckets. Never put a security finding in Skip without the user's explicit yes.
3. Apply the confirmed fixes.
4. If a fix turns out larger or riskier than expected, stop, and ask whether to do it or move it to the plan file.

## Phase 4: Test coverage

Runs last so it checks the final code, including Phase 1 and 3 changes.

1. Find the test setup: framework, test dirs, how tests are run (package scripts, Makefile, CI config, README). If the repo has no tests at all, say so in one line and ask whether to write a test plan file or skip this phase.
2. Run the existing suite (scoped to the affected area if the full run is slow). If a coverage tool is already configured (`--coverage`, `pytest-cov`, `go test -cover`, etc.), use it. Do not install new tooling without asking.
3. For each changed function/branch/behavior, check whether a test exercises it. Read the tests; don't trust filenames. Note:
   - New or changed code paths with no test
   - Tests that broke or now assert stale behavior
   - Edge cases the change introduced (error paths, empty/null input, boundaries) that nothing covers
4. Report gaps, one line each: location, what's untested, proposed test.
5. Triage into:
   - **Do now**: simple corrections. Update a stale assertion, fix a test broken by the change, add a few focused cases to an existing test file using its existing patterns and fixtures.
   - **Plan file**: larger overhauls. New test harness or framework, big fixture/mock rework, restructuring a suite, covering a large untested module, flaky or slow suite fixes. Write to the test plan file per the rules above.
   - **Skip**: trivial code not worth a test (pure wiring, generated code, config).
6. Do-now tests count as Default yes. Ask the user about Plan file and Skip items before writing them up.
7. Apply the Do-now tests, then rerun the affected tests and show pass/fail. Never weaken or delete an assertion just to get green; if a test fails because the code is wrong, stop and ask.

## Wrap-up

Short summary only:
- What simplify changed
- Plan file paths, if any were written
- Which nits and security findings were fixed, which were skipped or parked
- Tests added/fixed, test run result, and coverage gaps left open
- Changelog: if the repo has one (CHANGELOG*/HISTORY*/RELEASES*) and no entry or "Unreleased" line covers these changes, say so in one line; `/espi-commit` writes it. If there is none, say so and note `/espi-commit` will offer a plan for one.
- Next step: `/espi-commit`

## Output style

Caveman high, as much as possible. Invoke the `caveman` skill at high intensity before Phase 1 and stay in it through wrap-up.

- Caveman high for: all chat text, phase updates, findings, triage lists, and the wrap-up.
- Questions to the user are the exception: write AskUserQuestion questions, option labels and descriptions, and any question asked in chat, in plain, complete sentences (no caveman), so the user can understand and answer them. Back to caveman after.
- Security findings get full sentences with the why, then back to caveman.
- Normal prose only where caveman would hurt: code, test code, code comments, and plan files (a fresh session must read them cold).
- No preamble. Findings and questions, not narration.
