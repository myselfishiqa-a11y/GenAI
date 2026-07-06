---
name: review
description: Use when the user asks to review code, review a diff, or check changes before committing.
---

# Review Skill

## When to use
Trigger when the user says "review my changes", "check this diff", 
"is this code okay before I commit", or similar.

## Steps
1. Run `git diff` (or `git diff --staged` if changes are already staged) 
   to get the actual diff.
2. Go through the diff against this checklist:
   - **Correctness**: does the logic do what it claims to do?
   - **Error handling**: are exceptions/edge cases handled, or silently swallowed?
   - **Naming**: are variable/function names clear?
   - **Dead code**: any leftover debug prints, commented-out code, unused imports?
   - **Security**: any hardcoded secrets, API keys, or unsafe shell calls?
   - **Tests**: does the diff include or update tests for the changed behavior?
3. Report findings as a short list: issues found (with file + line context), 
   and what's good about the change. Don't rewrite the code yourself unless asked.

## Notes / Gotchas
- This is a review, not an auto-fix. Suggest changes, don't apply them silently.
-- If `git diff` returns empty output, tell the user there's nothing to review — 
  do not invent issues or describe changes that aren't in the actual diff.