# Design

## How it is built here

- **Run the planner autonomous, design only**: no task list, no genome, nothing built, nothing deployed. `sdd.md` sits at the seed's root. If the planner offers a genome next, decline: `2-plan` writes `tasks.md` instead.
- **Task types come from the PDD's §5.3 decision-nature column**, never from what the tenant holds. Name the step in each task's *Design Rationale* (`PDD step 4.3`): the checker matches types on it, and a task `NATURE-3` lists as unmatched had its type unchecked.
- **Components are exactly `contracts/components.md`**: seven Agents and one Coded Action App; no tools, no evaluation sets.
- **Add the two sections of `method/sdd-addendum.md`** right after `## Section 4: Integrations`, headings exactly as written: the claim entity with its write-ownership matrix, and *Design Feedback to PDD*.
- **The gate**: the planner's own checks first, then `python3 1-design/check_sdd.py sdd.md --pdd PDD.md`, which checks the design against the process and must exit 0; it warns when the design grows past the smallest case the PDD allows (`SIZE-1`). A rule you believe is wrong: say so in `PROGRESS.md` and a finding, and leave the document as it is.
- **Put every routing conclusion in a case condition over facts an Agent reports** (`3c-agents/cookbook.md`, *An Agent whose verdict routes a claim reports facts*). Arithmetic the case can do from reported figures is a case expression over integer cents, never an Agent output.
- **An input sliced to its budget keeps the failing checks first**: non-Pass entries and their evidence before the passes, then cut.
- **Gate tasks and SLA notifications go to the seat owner** (`Email:` with your sign-in email), never a group — `contracts/review-task.md`, *Who receives it*.

## What bites

| Issue | Fix |
|---|---|
| Two conditions share a display name — *Stage started* on six tasks | Condition names are one pool across the case (stage entry and exit, task entry, case exit); the planner does not check it and `uip maestro case validate` refuses it at `3d`. Name each for what it tests. |
| `validate --strict --sdd` rejects a task-output row at `3d` | Write each output row as a bare `Field -> outX`, nothing after it, and list the variable in the Case Variables table (`BIND-7`). |
| The planner prescribes `runs-sequentially` chains and gates that read the producer's output | Both fail on this tenant: order tasks with `selected-tasks-completed`, and read a variable an earlier task wrote (`3e-run/cookbook.md`, *A routing guard sends a claim down the wrong lane*). |

## Reading the checker

`FAIL` reaches the built plan · `WARN` is worth a look and does not stop a build · `NOTE` is something it could not decide, which is never a pass.

**Read three rules before writing**: `HANDOFF-3` (no SME item left `Blocking = yes`), `ACT-1` (how a gateway's task block names its Action output), `OWN-1` (the write-ownership matrix and the entity table name the same writers).

**Three ways a design passes both gates and still cannot be built:** `ARG-1` — an `rpa` task bound to an argument the automation does not have; read arguments from `uip or packages entry-points`. `JS-1` — a helper in an `=js:` expression that nothing defines (`nowIso()`); write it inline. `ACT-2` — a gateway whose outputs never map the platform's literal `Action`.
