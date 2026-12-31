# The case

## How it is built here

**The Coded Action App, first** (`uipath-coded-apps`): at `Build/claim-review-<seat>/`, beside the solution, never inside it; contract in `action-schema.json`, deployed with `--folder-key <seat folder key>`, recorded in `PROGRESS.md`. Its tasks open blank until `3f`. The case binds it by name, with the seat folder as `folderPath`.

**Why `sdd convert`, although the case skill says never to build from it.** The `.case.ts` route cannot write this case's records: `case check` and `compile` refuse every column of a folder-scoped entity unless it is a solution resource, which deploys a twin in `-Deploy` that the write then targets. So convert generates the plan and every fix is scripted. If a newer skill writes to `ClaimCase<seat>` by name and folder key, use it and log that.

**The plan, generated**, from inside the solution folder:

```bash
uip maestro case init <project>
uip maestro case sdd resolve sdd.md --out tasks/registry-resolved.json
uip maestro case sdd convert sdd.md --resolved tasks/registry-resolved.json --out <project>/caseplan.case
```

- **`Data.Unresolved[]` is the work left.** Fix a shape in `sdd.md` and re-convert before patching it; every patch lives in one `regen.sh` (convert, splices, patches below, `bindings sync`, the drop in *What bites*). Convert re-mints the case and task ids each run: set them back in the script.
- **Convert can type an `rpa` output `string`** (a file, a boolean) and strict accepts it: set each to the type `uip maestro case tasks describe --type rpa --id <id>` reports (after `uip maestro case registry pull`), each Agent output to its `entry-points.json` type. A script output typed `jsonSchema` arrives as an object: stringify it for a string Agent input.
- **Convert can key a gate's output with another case variable's id** (`settlementJson`, `reviewerNotes`, `reviewedAt`, on either gate): rename it with convert's suffix (`settlementJson1`).
- **SLA escalations**: convert writes generic names, so set the SDD's in the script; it reads stage SLA recipients only from columns headed `At-Risk Action` and `Breach Action`, each cell `Notify: Email:<address>`.
- **An Agent's folder in `sdd.md` is `solution_folder`**; prose there lands in the binding and makes `sdd resolve` ambiguous. Run `registry pull --solution-id <id>` before `resolve`, or it sees none of them; add `--force` when a describe still finds nothing.
- **The app's schema read back**: `uip maestro case tasks describe --type action --id <app deployment id>`; the outcomes are the options of output `Action`.

**The gates**:

```bash
python3 3d-case/check_caseplan.py <path-to>/caseplan.case
uip maestro case validate <path-to>/caseplan.case --strict --sdd sdd.md
```

Run the checker as it ships; the **full** validator (never `--skeleton-v2`) must say `Valid`. Then *Canvas*, `uip solution upload Build/ClaimCase-<seat>`, and the designer link to your operator.

## What bites

| Issue | Fix |
|---|---|
| An `app` or `entity` resource appears under `resources/solution_folder/` | `bindings sync` writes app and entity entries into `bindings_v2.json`, and `case spec`, `refresh`, `pack` and `upload` re-create the resources from them (the entity one is the `-Deploy` twin). Drop both entries after every sync, `uip solution resources remove` the resources, and check no package holds either; `STRICT_BINDINGS_SIDECAR_STALE` is then expected. |

## Structure

| Issue | Fix |
|---|---|
| A clean claim still raises a human gate | A `skipCondition` does not stop it. Make the gate `Required: No`, entered on `=js:String(vars.allChecksPassed).toLowerCase() !== "true"`, and give the next task a second DNF group on the gate's predecessor with `=== "true"`; both booleans default to `false`. |
| A claim refused at a gate never reaches Denied | A refusal exit that does not complete the stage fires `selected-stage-exited`, never `selected-stage-completed`: enter the lane on the event the origin's exit fires, with exact-inverse decision tests. |
| The claim record is written five times in one stage | **One write per stage**, as its last required task; a stage with a gate writes before it opens and after it closes. |

## Canvas

**Place every stage in the script**: convert writes no layout, and a partial one crashes the designer.

```
    ┌────────┐   ┌───────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
 ●─▶│ Intake │──▶│ Screening │──▶│ Analysis │──▶│  Review  │──▶│ Approved │
    └────────┘   └───────────┘   └──────────┘   └──────────┘   └──────────┘
         │             │                                       ┌──────────┐
         ▼             ▼                                       │  Denied  │
    ┌───────────┐ ┌───────────┐                                └──────────┘
    │  Missing  │ │ Awaiting  │
    │  details  │ │inspection │
    └───────────┘ └───────────┘
```

**Nothing overlaps** (a card is ~304 px wide, 230 px plus ~45 px per task tall): first row `y = 220`, `x = 220, 580, 940, 1300, 1660`; Denied `x = 1660` clear below Approved; second row `y = 780`, `x = 220, 580`.

## Writing to a folder-scoped entity: use the V3 activities

V2 activities resolve entity names at tenant level only (`[102003] … not found at tenant level`). Ask `uip maestro case spec` for `CreateEntityRecord_V3` / `UpdateEntityRecord_V3` as `--object-name`, `entityScope: folder`; the entity goes in `--input-details`, never in `--object-name`.

- **Spell every parameter as `uip is resources describe uipath-uipath-dataservice <object> --operation <op>` says on the day.** The connector ignores an unknown name, and the write fails as *not found at tenant level*. The update's operation is `Replace`, and its `sdd.md` rows are named `entityScope`, `folderEntityName`, `folderEntityName_folderKey`.
- **Entity name and folder key are literals** (`ClaimCase<seat>`, the seat folder GUID) in `sdd.md` and the plan, never an entity binding (it writes to the twin). `case spec` needs the entity name: pass it, write the literal into the plan in the script, and drop the twin resource the spec adds.
- **The connection binding needs a default**, or the first write faults `102010 … Parameter 'Connection'`: default `ConnectionId` and its folder key to the Shared connection and the `Shared` folder.
- **The create returns `Id`**: the SDD row is `response.Id -> recordId`, and later writes pass it as `recordId`.

## What only a run shows

| Issue | Fix |
|---|---|
| Tasks start on stage entry despite their own entry conditions | Tasks sharing one task set lose their `entryConditions` in the compiled `caseplan.case.bpmn`: give each conditioned task its own set, and look for each rule in the compiled file's `caseDeterministicRules` (the file also embeds the whole plan, so a plain search always finds it). |
| Two `entryConditions` on one element, meant as alternatives | They are **ANDed**, on stages too: merge them into one condition, one DNF group per row. |
