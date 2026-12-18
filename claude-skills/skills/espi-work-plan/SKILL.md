---
name: espi-work-plan
description: Work a refactor/test plan file (or several, or plain instructions) to completion. Splits the work into tasks, hands them to sub-agents (Sonnet where it can manage, the main model where it can't) for token efficiency, verifies each result, and removes finished sections until the plan file is ready to delete. Asks the user about open questions and judgement calls. Trigger on "/espi-work-plan", "espi work plan", "work the plan", or "work this plan file".
---

# espi-work-plan

Goal: every item in the plan done and verified, and only the plan file's header line left, so it is ready to delete. Main agent orchestrates; sub-agents do the reading and editing. Talk caveman high throughout (see Output style).

Plan files follow the "Plan files" section of `../espi-review/SKILL.md` (location, how to find them, section fields, header line). Door labels and blast radius follow its "Doors" section. Follow its "Shared rules" section too. Read all three sections once before Phase 1. When removing sections, keep the header line; the file is finished when only the header line remains.

## Hard rules

- ALWAYS ask the user (AskUserQuestion) on judgement calls: open questions in the plan, unclear scope, a task that grows past its plan, a major user behavior change, a public API change that is a one-way door. Fixes that fit Default yes need no ask. Batch related questions into one prompt.
- NEVER commit, push, stage, tag, or touch GitHub. Same for sub-agents. Leave changes in the working tree.
- Never trust a sub-agent's report alone. Check its `git diff --stat` and run the verify command before marking a task done.
- Never weaken or delete an assertion to get tests green. Code wrong → stop and ask.
- Two writers never touch the same file at the same time.
- One-way door (see Doors) → never run it, or brief a sub-agent to, without the user's yes after you've stated its blast radius.

## Phase 1: Find the plan

1. Input: plan file path(s), a folder, or instructions in chat. None given: find plan files per espi-review's rule (whole-repo search for the header line), including its offer to migrate stray ones to `docs/plans/`. One found → use it, say so in one line. Several → ask which (multi-select). None → ask the user for the plan.
2. Read the plan file(s) in full. Check whether the code already has each section done: spot-check yourself for 3 sections or fewer; otherwise hand the section texts to one lookup agent (see Model choice) and get back a done/not-done list. Already-done sections: tell the user, remove them from the file.

## Phase 2: Break into tasks

1. Turn each section (or each instruction) into one or more tasks. Section fields map over: **Where** → Files, **Proposed approach** → the brief, **Suggested scope** → scope limits, test command (test plans) or the repo's verify command → Done when. Each task gets:
   - **Goal**: one line
   - **Files**: what it reads and writes
   - **Done when**: concrete check (test command, behavior, grep comes up empty)
   - **Depends on**: other tasks, if any
   - **Model**: see Model choice
   - **Door**: `[2-way]` or `[1-way]`. Take the plan's Door field, but recheck it against the code; plans go stale.
2. Find dependencies and file overlap (two-writers rule, see Hard rules).
3. Collect every open question: the plan's "Risks / open questions", anything ambiguous, anything where the approach is a choice, and every one-way task (with its blast radius and your go / make-it-two-way / park call). Ask them all in one batched AskUserQuestion before starting work. Fold the answers into the task briefs.
4. Show the task list in caveman: one line each, `#n [model] [door] goal — files — deps`. Then start. Don't wait for a go-ahead unless questions came up that changed the plan shape.

## Model choice

Spend main-model tokens only where they pay off.

- **Sonnet** (`model: "sonnet"`): well-scoped, mechanical, or pattern-following work whose done-when check is mechanical. Rename/move/extract with a clear target, apply one pattern across files, add tests following existing fixtures, update stale assertions, delete dead code, small 1–3 file refactors with an approach spelled out in the plan.
- **Main model** (omit `model`): design-heavy or cross-cutting. Changes to architecture or public API, choosing between approaches, untangling coupled modules, new test harness, anything the plan leaves vague, anything that needs judgement mid-task. Unsure which → main model.
- **Read-only lookups**: Haiku or `Explore` (prefer `cavecrew-investigator` when installed; its reports are compressed).
- Sonnet comes back stuck or wrong → retry once on the main model with what Sonnet learned.
- Tiny edits (a line or two you already know) → do inline. A sub-agent costs more than the edit.

## Phase 3: Run the tasks

1. Launch independent tasks in parallel (several Agent calls in one message). Dependent tasks, and tasks blocked by the two-writers rule, wait for their predecessors.
2. Every brief is self-contained. The sub-agent has no context, so include:
   - The plan section text it implements (paste it, don't just point at the file)
   - User answers that apply
   - Files it may write; files it must not touch
   - The done-when check and the test command
   - Rules: paste the Hard rules that apply to it, plus: don't edit the plan file; don't widen scope; stop and report if the task is bigger or different than described, or if it turns into a one-way door the brief didn't approve
   - Report format: caveman, short. Files changed, what was done, verify result, anything left or surprising. No diff dumps.
3. On each result:
   - Check it: `git diff --stat`, then run the done-when check yourself, scoped tests only (never the full suite here). Read the hunks only when the stat looks off (unexpected files, unexpected size) or the task was design-heavy.
   - Good → mark done.
   - Wrong or partial → re-brief with the specific gap (escalate model if Sonnet missed it). Judgement call, or grew past its plan → ask: do it now, split it, or leave it in the plan.
4. Once a wave is checked (a batch of parallel tasks, or a single sequential task), remove the finished sections from the plan file in one edit (or the finished part, if a section spans several tasks).
5. Keep the user posted with one caveman line per finished task. No narration between.

## Phase 4: Finish

1. Run the full test suite (or the plan's verify command) once all tasks are done. Show pass/fail.
2. Only the header line left in the plan file → tell the user it's ready to delete and ask whether to delete it now.
3. Anything left (skipped, blocked, user deferred) → list it, and ask per item: keep in the plan file, or drop. The plan file only stays if items remain in it.

## Wrap-up

Short, caveman. Report: tasks done with model used, test result, leftover items and why, plan file status (deleted / ready to delete / kept with N items).

## Output style

Caveman high. Invoke the `caveman` skill at high intensity before Phase 1 and stay in it through wrap-up.

- Caveman high for: chat text, task list, progress lines, and wrap-up. Sub-agent report format is set in the Phase 3 brief.
- Questions to the user are the exception: write AskUserQuestion questions, option labels and descriptions, and any question asked in chat, in plain, complete sentences (no caveman), so the user can understand and answer them. Back to caveman after.
- Normal prose where caveman would hurt: code, code comments, test code, sub-agent briefs (a cold agent must read them unambiguously), and any text left in the plan file.
- No preamble.
