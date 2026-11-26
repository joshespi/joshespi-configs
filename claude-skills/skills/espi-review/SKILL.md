---
name: espi-review
description: The user's review process for current changes. Runs /simplify, parks big refactors in a plan file for a separate session, then runs /caveman-review and fixes the worthwhile nits. Asks the user about judgement calls throughout. Trigger on "/espi-review", "espi review", or "run my review process".
---

# espi-review

Three phases, in order: simplify, caveman-review, fix nits. Do not skip ahead or reorder.

## Hard rules

- ALWAYS ask the user (AskUserQuestion) on judgement calls. Never silently decide scope, skip a finding, or pick between reasonable approaches. Batch related questions into one prompt.
- NEVER commit, push, stage, tag, or touch GitHub. Leave changes in the working tree. When done, suggest `/espi-commit`.
- Review the current diff (working tree vs. default branch/HEAD) unless the user names a different target.
- If there is no diff to review (repo has no commits so no HEAD, everything is untracked, or the diff is empty), do NOT ask for a scope. Assume the user wants the ENTIRE codebase reviewed: all tracked and untracked source files, excluding gitignored files, dependencies, build output, and lockfiles. Say in one line that you're reviewing the whole codebase, then proceed. Pass that file set explicitly to `simplify` and `caveman-review` in place of a diff.

## Phase 1: Simplify

1. Invoke the `simplify` skill on the current changes.
2. While it runs, sort what comes up into two buckets:
   - **Do now**: small, local cleanups. Apply them.
   - **Needs its own session**: major refactors (touches many files, changes architecture or public APIs, needs design or sequencing, risky without scoping). Do NOT attempt these.
3. For anything ambiguous between the buckets, or any cleanup that changes behavior or API shape, ask the user before applying.
4. If the "own session" bucket is non-empty, write a plan file (see below). If it's empty, skip the file and say nothing about it.

### Refactor plan file

- Location: follow an existing convention if the repo has one (`docs/plans/`, `docs/refactors/`, `plans/`). Otherwise ask the user where it should go; suggest `docs/refactor-plans/<short-kebab-topic>.md`.
- One file per review run, one section per refactor.
- Write it so a fresh session with no context can pick it up. Each section:
  - **Title**
  - **Why**: the problem, in a sentence or two
  - **Where**: files/functions, with paths
  - **Proposed approach**: rough shape, not a full design
  - **Risks / open questions**
  - **Suggested scope**: what is in and out
- Tell the user the file path, and that they can start a new session with it as the brief. Do not start that session yourself.

## Phase 2: Caveman review

1. Only after Phase 1 is finished, invoke the `caveman-review` skill on the current diff (which now includes the simplify changes).
2. Show its findings to the user as-is, one line each: location, problem, fix.
3. Do not fix anything yet.

## Phase 3: Fix nits

1. Triage the caveman-review findings into:
   - **Worthwhile**: real improvements that are cheap and safe.
   - **Skip**: subjective, churny, or not worth the diff noise.
   - **Bigger than a nit**: belongs in the plan file (append to it, or create it per the rules above).
2. Ask the user to confirm the triage, especially anything in Skip. Let them move items between buckets.
3. Apply the confirmed worthwhile fixes.
4. If a fix turns out larger or riskier than expected, stop, and ask whether to do it or move it to the plan file.

## Wrap-up

Short summary only:
- What simplify changed
- Plan file path, if one was written
- Which nits were fixed, which were skipped
- Next step: `/espi-commit`

## Output style

Terse. No preamble. Findings and questions, not narration.
