---
name: espi-commit
description: Plan commits for the user's current changes. Groups changed files per commit with caveman-style messages (no feat:/fix: prefixes) and space-delimited file lists the user pastes after git add. Claude never commits, stages, pushes, or touches GitHub. Trigger on "/espi-commit", "espi commit", or "plan my commits".
---

# espi-commit

Run `/caveman-commit` style analysis on the working tree, then hand the user the commit messages and file lists. The user stages and commits themselves.

## Hard rules

- NEVER run `git commit`, `git add`, `git push`, `git tag`, `git merge`, or `git checkout -b`.
- NEVER interact with GitHub in any way (no `gh`, no API calls, no GitHub MCP tools, no browser).
- Read-only git only: `git status`, `git diff`, `git diff --stat`, `git log`.
- NO conventional-commit prefixes. No `feat:`, `fix:`, `bug:`, `chore:`, `docs:`, scopes, etc. Message starts with the verb.
- Do NOT output branch, PR, or merge commands. The only commands you print besides commit messages are the version tag commands (step 6).

## Steps

1. Inspect changes: `git status --short`, `git diff`, `git diff --cached`. Include untracked files.
2. **Release files check (before writing commits).** Find files that carry a version or release notes: CHANGELOG*/HISTORY*/RELEASES*, and version files (`*.toc` `## Version:`, package.json, pyproject.toml, Cargo.toml, VERSION, plugin manifests, etc.). Also run `git tag --list --sort=-v:refname`.
   - Decide the next version now (patch/minor/major, one-line reason), using the highest tag AND the version files. Pick a version no existing tag uses. Never plan to move or delete an existing tag.
   - If the repo has a changelog: make sure it has an entry for the new version covering these changes. Rename an "Unreleased" heading to the new version, or add a new entry in the file's existing style. Do not invent entries for past versions.
   - If version files exist: bump every one to the new version so they agree with each other and the tag.
   - Edit these files yourself (editing is allowed; staging/committing is not), and include them in the last commit's file list.
   - If tags, version files, and changelog disagree (e.g. toc says 1.7.0, latest tag 1.8.0, changelog has no 1.8.0), use AskUserQuestion to settle the target version before editing. Mention any gap you left alone in one line.
   - If the repo has no changelog, no version files, and no tags: skip this step.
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

6. **Version tag (MANDATORY final section, never skip silently).**
   - Use the version decided in step 2. Version files and changelog are already updated and in the last commit, so the tag lands on the right commit.
   - If tags or a version file exist: print the tag commands for that version:
     ```powershell
     git tag -a vX.Y.Z -m "vX.Y.Z"
     ```
     ```powershell
     git push origin vX.Y.Z
     ```
     Match the repo's existing tag style (`v1.2.3` vs `1.2.3`). Tag commands are run AFTER the commit, never before.
   - If neither exists: print exactly `Tag: none applicable (no existing tags or version file).` Never omit this section.

## Output style

Terse. No preamble, no recap. Commits, then the Tag section.
