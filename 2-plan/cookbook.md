# Plan

## How it is built here

- `tasks.md` at the seed's root in the row format of the planner's `plan-and-tasks-format.md`: `## Task T<N> — <skill> — <title>`, then `Status:`, `Blocked by:`, the skill prompt and `Validate:`. The planner writes it only for a request with no SDD, so write it yourself.
- The Coded Action App is a stand-alone task (beside the solution, deployed to the seat folder), ordered before the case.
- **`Status:` lines**: each later block sets the `Status:` line of every task it finishes. Hand-over (`5-ship`) closes every task before it; the process app's tasks come after it and stay open.

## What bites

| Issue | Fix |
|---|---|
| The planner's task format rejects `uipath-troubleshoot` or `uipath-planner` as a task's skill | Follow `AGENTS.md`'s block table — Verify to `uipath-platform` and `uipath-troubleshoot`, Hand over to `uipath-solution` and `uipath-planner` — and log the disagreement. |
