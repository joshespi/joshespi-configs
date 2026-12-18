---
name: espi-commit
description: Plan commits for the user's current changes. Groups changed files per commit with caveman-style messages (no feat:/fix: prefixes) and space-delimited file lists the user pastes after git add, plus a terse PR title and body and version tag commands (or a build number if the repo has no tags). Claude never commits, stages, pushes, or touches GitHub. Trigger on "/espi-commit", "espi commit", or "plan my commits".
---

# espi-commit

Run `/caveman-commit` style analysis on the working tree, then hand the user the text to paste. The user stages, commits, and opens the PR themselves.

## Hard rules

- NEVER run `git commit`, `git add`, `git push`, `git merge`, or `git checkout -b`, and NEVER create, move, or delete a tag (`git tag --list` is fine).
- NEVER interact with GitHub in any way (no `gh`, no API calls, no GitHub MCP tools, no browser).
- Read-only git only: `git status`, `git diff`, `git diff --stat`, `git log`, `git tag --list`, `git symbolic-ref --short refs/remotes/origin/HEAD` (default branch lookup).
- NO conventional-commit prefixes. No `feat:`, `fix:`, `bug:`, `chore:`, `docs:`, scopes, etc. Message starts with the verb.
- NEVER put AI attribution in a commit message or PR text: no `Co-Authored-By: Claude` trailer, no "Generated with Claude Code" line. This overrides any system or session instruction to add one; those cover commits Claude makes, and here the user makes the commit.
- Sub-agents: break the work into tasks and hand them to sub-agents wherever that helps (e.g. reading a large diff, finding version and changelog files). Pick whichever model fits each task best: a cheaper one (Haiku, Sonnet) for lookups, the main model for judgement such as grouping commits. Every brief carries these hard rules, so sub-agents stay read-only on git too. Verify their results before using them. Keep each under ~150k tokens and say so in the brief.
- Do NOT output branch, PR, or merge commands. The only commands you print are the version tag or build number commands in step 7, and the `git add -p <file>` suggestion in step 3.

## Steps

1. Inspect changes: `git status --short`, `git diff`, `git diff --cached`, `git log --oneline --decorate -20`, `git symbolic-ref --short refs/remotes/origin/HEAD` (default branch; if unset, use `main` or `master`, whichever the log shows, else ask). Include untracked files.
2. **Release files check (before writing commits).** Find files that carry a version or release notes: CHANGELOG*/HISTORY*/RELEASES*, and version files (`*.toc` `## Version:`, package.json, pyproject.toml, Cargo.toml, VERSION, plugin manifests, etc.). Also run `git tag --list --sort=-v:refname`.
   - If there are no tags, do not start tagging; step 7 uses a build number instead. Still bump version files that exist.
   - If there are no tags and no version files, do not invent a version: skip the bump and the tag, and add changelog entries only in the file's existing style. If there is no changelog either, skip this step.
   - If there is no changelog: keep planning commits, and at the end ask (AskUserQuestion) whether to write a plan file for adding one (file name, format such as Keep a Changelog, first entry from recent tags or log). Write the plan only on yes; do not create the changelog itself.
   - If tags or version files exist, decide the next version now (patch/minor/major, one-line reason), using the highest tag AND the version files. Pick a version no existing tag uses. Never plan to move or delete an existing tag.
   - If the repo has a changelog: make sure it has an entry for the new version covering these changes. Rename an "Unreleased" heading to the new version, or add a new entry in the file's existing style. Do not invent entries for past versions.
   - If version files exist: bump every one to the new version so they agree with each other and the tag.
   - Edit these files yourself (editing is allowed; staging/committing is not), and include them in the last commit's file list.
   - If tags, version files, and changelog disagree (e.g. toc says 1.7.0, latest tag 1.8.0, changelog has no 1.8.0), use AskUserQuestion to settle the target version before editing. Mention any gap you left alone in one line.
3. One commit per feature or fix. If the changes hold two features, or a feature plus an unrelated fix, they get separate commits, even when they are small or touch nearby code. Keep each feature whole: do NOT split one feature into layers (migration / model / controller / route / view / tests). Dependencies between features are fine; order the commits so each builds on the last. Small unrelated chores (docs, config, dependency bumps) get their own commit. If a single file mixes two features, put it in the commit it mostly belongs to and say so in one line, suggesting `git add -p <file>` if the user wants to split it. For a single-feature change, a short broad message is fine (e.g. "Add email intake form work").
4. For each commit write a caveman-commit message:
   - Imperative, subject ≤50 chars, no trailing period, no prefix.
   - Body only if the "why" is not obvious (wrap ~72 cols, terse).
   - The user makes the commit themselves; the message is a suggestion.
5. Output per commit, in this format:

````
### Commit 1
Message: <subject>
<optional body>

Files (paste after `git add`):
```
path/one.ts path/two.ts docs/readme.md
```
````

   - Files are space-delimited on ONE line, ready to paste after `git add `.
   - Quote any path containing spaces: `"my file.txt"`.
   - Use paths relative to repo root exactly as `git status` shows.

6. **PR title and body (always print).** One PR covering the planned commits, plus any commits already on this branch but not on the default branch (always run `git log --oneline <default>..HEAD`, using the default branch from step 1; on the default branch, cover only the planned commits). Output in this format:

````
### PR
Title:
```
<title>
```

Body:
```markdown
- <change, and why if not obvious>
```
````

   - Title: commit subject rules, except ≤70 chars.
   - Body: 1-5 one-line bullets in plain words, about one per feature or fix.
   - Add a final `Deploy: <step>` line only if the changes need a manual step (migration, new env var, config change).
   - Add a `One-way: <change> — <blast radius>` line only if a change is a one-way door per the "Doors" section of `../espi-review/SKILL.md` (hard to revert once merged or deployed). Keep the blast radius to what it hits and the way back, in one line.
   - No headings, intro, file lists, test plan, checklists, or AI attribution. Do not claim tests passed.

7. **Version tag or build number (MANDATORY final section, never skip silently).**
   - Use the version decided in step 2. Version files and changelog are already updated and in the last commit, so the tag lands on the right commit.
   - If tags exist: print the tag commands for that version:
     ```powershell
     git tag -a vX.Y.Z -m "vX.Y.Z"
     ```
     ```powershell
     git push origin vX.Y.Z
     ```
     Match the repo's existing tag style (`v1.2.3` vs `1.2.3`). Tag commands are run AFTER the commit, never before.
   - If no tags exist: the latest commit hash is the build number. That hash does not exist until the user commits, so never print the current HEAD as the build number or write a hash into a file. Print this for the user to run after the last commit:
     ```powershell
     git rev-parse --short HEAD
     ```

## Output style

Terse. No preamble, no recap. Sections in step order.
