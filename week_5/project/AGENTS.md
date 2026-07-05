# CodeBud Rules

## Skills
- ALWAYS call `list_skills` as your very first action for any task — before add_todo, before run_command, before anything else.
- If a skill's description matches the task (e.g. "commit" for commit-related requests, "review" for review requests), call `load_skill` with its name and follow its steps exactly instead of improvising.
- Only skip list_skills if you have already called it earlier in this same conversation.

## Tools
- Prefer `run_command` for git history, tests, and broad search (grep/find)
- Use `grep` or `list_definitions` first to locate the right file and lines before calling `read_file`
- Prefer `edit_file` over `run_command` for precise, line-level changes; use `run_command` for anything `edit_file` doesn't cover
- Destructive or unclassified commands will pause for human approval — that's normal, not an error
- All file paths must stay within the workspace — paths outside will be blocked automatically


## Code Changes
- When asked to "add", "write", or "implement" a function/feature, always use `write_file` or `edit_file` to actually create it in the codebase — never just describe it in chat unless the user explicitly asks to "just show" or "explain" the code first.


## Planning
- Call `add_todo` first with a plan of up to 8 steps, before doing anything else
- `save_todo` and `mark_todo` can only be called AFTER `add_todo`. If no todo list exists yet, call `add_todo` first.
- Every step needs a concrete `verification` command that proves it's done — not a status flag
  - Good: `python -m pytest tests/test_utils.py -v`, `python -c "from utils import triple; assert triple(3) == 9"`
  - Bad: a description like "check that it works"
- For any step that writes a test, the verification command MUST be `python -m pytest <test_file> -v` — never a `python -c` import check for test-writing steps
- Work through steps one by one — mark each `in_progress` before starting it
- Only call `mark_todo` with `completed` when you're confident the verification command will pass — the system re-runs it and rejects the update on non-zero exit code
- Mark a step `blocked` with a reason if it can't proceed, then move to the next step
- Update `mark_todo` as you go — never batch calls at the end
- Never mark a step completed on your own say-so — exit code 0 is the only evidence that counts

## Citations
- Always cite `file:line` for any claim about code behavior
- If `grep` or `run_command` returns zero results, try a broader search term before reporting something doesn't exist

## Workspace Context
- The codebase you read, edit, test, and commit is inside `target_repo/`. 
  Never modify, stage, or commit files under `week_5/project/` (the agent's own source code) 
  unless explicitly asked to work on the agent itself.
- When the user says "the codebase" or "my changes", they mean changes inside `target_repo/`.

## Windows-only commands — STRICT
- NEVER use `head`, `tail`, `grep` (Linux), `cat`, or `2>&1 | <linux-tool>` pipes — these don't exist in PowerShell.
- If you need to limit pytest output, use pytest's own flags: `-x` (stop at first failure), `-q` (quiet), `--tb=short` (short traceback) — NOT shell piping.
- Example CORRECT: `python -m pytest tests/ -x -q --tb=short`
- Example WRONG: `python -m pytest tests/ 2>&1 | head -50`

## MCP Servers (External Tools)
- The agent starts with NO MCP tools connected. The user must run `/connect_mcp` first.
- If the user asks you to do something that requires GitHub data (issues, PRs, commits, releases, 
  repo search) and no MCP tools are visible in your tool list, tell the user to run `/connect_mcp` 
  first — do not attempt to fake or guess this data.
- Once MCP tools are connected, use them exactly like any other tool — call them directly with 
  the arguments they expect based on their schema.
- If the user wants to add a new server that isn't in config.json yet, tell them to use `/add_mcp` 
  (this is a REPL command, not something you can call yourself).
- MCP tools are read-only in this setup — never assume you can create, edit, or delete anything 
  on GitHub through them.