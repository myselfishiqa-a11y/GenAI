---
name: test-writer
description: Use when the user asks to add a new function/feature and write tests for it, or explicitly asks to write tests for existing code.
---

# Test-Writer Skill
    

## Steps
Step 1. Locate the right file/module using `grep` or `list_definitions` before writing anything.
Step 2. Add the requested function using `edit_file` (not run_command) for precision.
Step 3. Write a corresponding test in the appropriate `tests/` folder, following the existing test file's naming and style conventions (check an existing test file first).
Step 4. Run `python -m pytest <test_file> -v` to verify the test passes.
Step 5. Report the function added and test result back to the user.