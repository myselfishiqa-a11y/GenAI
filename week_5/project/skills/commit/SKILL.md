---
name: commit
description: Use when the user asks to commit changes, save work, or create a git commit. Runs tests first, then stages and commits with a conventional commit message.
---

# Commit Skill

## When to use
Trigger this when the user says things like "commit this", "save my changes", 
"create a commit for the fix", or after completing a TODO list where changes 
need to be persisted to git.

## Steps
1. Run the test suite first using `run_command` (e.g. `pytest`). 
   - If tests fail, STOP and report the failure to the user. Do not commit broken code.
2. Run `git status` and `git diff` to see what changed.
3. Stage relevant files with `git add` (avoid `git add .` blindly — check 
   nothing sensitive like `.env` is being staged).
4. Write a commit message following Conventional Commits format:
   `<type>(<scope>): <short description>`
   Types: feat, fix, refactor, test, docs, chore
5. Run `git commit -m "<message>"`.
6. Confirm the commit hash back to the user.

## Notes / Gotchas
- Never force-push or amend without explicit user confirmation.
- If `.gitignore` doesn't cover `.env` or `.agent/`, warn the user before staging.
- Keep the commit message body empty unless the change is complex enough to 
  need explanation — subject line should be enough for most fixes.
- Stage relevant files with `git add` (avoid `git add -A`/`git add .` blindly — 
   review `git status` output first and only stage files that are clearly related 
   to the task at hand; if unrelated files show as modified, ask the user before 
   including them).
- Run the test suite scoped to relevant tests only (e.g. `pytest tests/` if a 
dedicated tests/ folder exists, not a bare `pytest` that collects the entire repo 
including unrelated examples).