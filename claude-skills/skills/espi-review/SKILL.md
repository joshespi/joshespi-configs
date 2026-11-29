---
name: espi-review
description: The user's review process for current changes. Runs /simplify, then /caveman-review and fixes the worthwhile nits, then checks test coverage of the changed code, applying small test fixes. Big refactors and test overhauls get parked in plan files for separate sessions. Asks the user about judgement calls throughout. Trigger on "/espi-review", "espi review", or "run my review process".
---

# espi-review

Four phases, in order: simplify, caveman-review, fix nits, test coverage. Do not skip ahead or reorder.

## Hard rules

- ALWAYS ask the user (AskUserQuestion) on judgement calls. Never silently decide scope, skip a finding, or pick between reasonable approaches. Batch related questions into one prompt.
- NEVER commit, push, stage, tag, or touch GitHub. Leave changes in the working tree. When done, suggest `/espi-commit`.
- Review the current diff (working tree vs. default branch/HEAD) unless the user names a different target.
- If there is no diff to review (repo has no commits so no HEAD, everything is untracked, or the diff is empty), do NOT ask for a scope. Assume the user wants the ENTIRE codebase reviewed: all tracked and untracked source files, excluding gitignored files, dependencies, build output, and lockfiles. Say in one line that you're reviewing the whole codebase, then proceed. Pass that file set explicitly to `simplify` and `caveman-review` in place of a diff, and use it as the coverage target in Phase 4.

## Phase 1: Simplify

1. Invoke the `simplify` skill on the current changes.
2. While it runs, sort what comes up into two buckets:
   - **Do now**: small, local cleanups. Apply them.
   - **Needs its own session**: major refactors (touches many files, changes architecture or public APIs, needs design or sequencing, risky without scoping). Do NOT attempt these.
3. For anything ambiguous between the buckets, or any cleanup that changes behavior or API shape, ask the user before applying.
4. If the "own session" bucket is non-empty, write a plan file (see below). If it's empty, skip the file and say nothing about it.

## Plan files

Used for both refactors (Phases 1 and 3) and test overhauls (Phase 4).

- Location: follow an existing convention if the repo has one (`docs/plans/`, `docs/refactors/`, `plans/`). Otherwise ask the user where it should go; suggest `docs/plans/<short-kebab-topic>.md`.
- One file per kind per review run: refactors in one (e.g. `refactor-<topic>.md`), test work in another (e.g. `tests-<topic>.md`). One section per item.
- Write it so a fresh session with no context can pick it up. Each section:
  - **Title**
  - **Why**: the problem, in a sentence or two
  - **Where**: files/functions, with paths
  - **Proposed approach**: rough shape, not a full design
  - **Risks / open questions**
  - **Suggested scope**: what is in and out
- Test plan sections also list the untested behaviors/cases to cover and the test command to verify.
- Plan files are temporary. Start each one with this line so the session that picks it up knows: `> Delete this file once every section below is done (or moved elsewhere). Remove a section as soon as it's completed.`
- Before writing a new plan file, check the plan folder for existing ones. If a plan's work is already done in the code, tell the user and offer to delete it. Never leave a finished plan file behind.
- Tell the user the file path, and that they can start a new session with it as the brief. Do not start that session yourself.

## Phase 2: Caveman review

1. Only after Phase 1 is finished, invoke the `caveman-review` skill on the current diff (which now includes the simplify changes).
2. Show its findings to the user as-is, one line each: location, problem, fix.
3. Do not fix anything yet.

## Phase 3: Fix nits

1. Triage the caveman-review findings into:
   - **Worthwhile**: real improvements that are cheap and safe.
   - **Skip**: subjective, churny, or not worth the diff noise.
   - **Bigger than a nit**: belongs in the refactor plan file (append to it, or create it per the rules above).
2. Ask the user to confirm the triage, especially anything in Skip. Let them move items between buckets.
3. Apply the confirmed worthwhile fixes.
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
6. Ask the user to confirm the triage before writing tests.
7. Apply the Do-now tests, then rerun the affected tests and show pass/fail. Never weaken or delete an assertion just to get green; if a test fails because the code is wrong, stop and ask.

## Wrap-up

Short summary only:
- What simplify changed
- Plan file paths, if any were written
- Which nits were fixed, which were skipped
- Tests added/fixed, test run result, and coverage gaps left open
- Next step: `/espi-commit`

## Output style

Terse. No preamble. Findings and questions, not narration.
