# Design

## How it is built here

- **Run the planner autonomous, design only**: nothing built, nothing deployed; `sdd.md` at the seed's root.
- **Task types come from the PDD's §5.3 decision-nature column**, never from what the tenant holds. Name the step in each task's *Design Rationale* (`PDD step 4.3`): the checker matches types on it, and a task `NATURE-3` lists as unmatched had its type unchecked.
- **Components are exactly `contracts/components.md`**: seven Agents and one Coded Action App; no tools, no evaluation sets.
- **Add the two sections of `method/sdd-addendum.md`** right after the chapter `## 7. Systems and Integrations`, headings exactly as written: the claim entity with its write-ownership matrix, and *Design Feedback to PDD*.
- **The gate**: the planner's own scripts first, then `python3 1-design/check_sdd.py sdd.md --pdd PDD.md`, which checks the design against the process and must exit 0; it warns when the design grows past the smallest case the PDD allows (`SIZE-1`). A rule you believe is wrong: say so in `PROGRESS.md` and a finding, and leave the document as it is.
- **Put every routing conclusion in a case condition over facts an Agent reports** (`3c-agents/cookbook.md`, *An Agent whose verdict routes a claim reports facts*). Arithmetic the case can do from reported figures is a case expression over integer cents, never an Agent output.
- **The case's recheck of the settlement starts from the form and the policy, not from the Agent's lines**: which sublimit a category falls under as well as its amount, the vacancy reduction, the aggregate. A figure that is not a number is unreadable (`PDD.md` BR-44), never a pass. When a check of the case overrules an Agent, the record gets the corrected verdict.
- **Gate tasks and SLA notifications go to the seat owner** (`Email:` with your sign-in email), never a group — `contracts/review-task.md`, *Who receives it*. Convert reads stage recipients only from columns headed `At-Risk Action` and `Breach Action`.

## What bites

| Issue | Fix |
|---|---|
| Two conditions share a display name — *Stage started* on six tasks | Condition names are one pool across the case (stage entry and exit, task entry, case exit); the planner does not check it and `uip maestro case validate` refuses it at `3d`. Name each for what it tests. |
| `validate --strict --sdd` rejects a task-output row at `3d` | Write each output row as a bare `Field -> outX`, nothing after it, and list the variable in the Case Variables table (`BIND-7`). |
| A stage that waits for the assessor's report by entering itself again leaves an open incident (450007) on a claim that looks finished | Loop inside the stage: the check runs again when the pause ends and the report is not ready. |
| Every rule number is covered and one of its conditions is not | Read each condition inside a rule against the design. BR-41's *coverage is ambiguous* was missed this way, and no planted problem shows it. |
| The planner prescribes `runs-sequentially` chains and gates that read the producer's output | Both fail on this tenant: order tasks with `selected-tasks-completed`, read a variable an earlier task wrote, and test for the outcome you want (`'' !== 'Deny'` is true, so an unset decision takes the approved path). |

## Reading the checker

`FAIL` reaches the built plan · `WARN` is worth a look and does not stop a build · `NOTE` is something it could not decide, which is never a pass.

**Read two rules before writing**: `ACT-1` (how a gateway's task block names its Action output), `OWN-1` (the write-ownership matrix and the entity table name the same writers).

**Three ways a design passes both gates and still cannot be built:** `ARG-1` — an `rpa` task bound to an argument the automation does not have; read arguments from `uip or packages entry-points`. `JS-1` — a helper in an `=js:` expression that nothing defines (`nowIso()`), or `Intl`, which the case runtime lacks; write it inline. `ACT-2` — a gateway whose outputs never map the platform's literal `Action`.
