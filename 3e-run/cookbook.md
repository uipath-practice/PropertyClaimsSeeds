# Deploying the case and running it

## How it is built here

- **Aim each run** with the case's `scenario` plus a paired `in_Discrepancy` (`profileId` repeats a claimant); a scenario alone does not guarantee a route. Prefer an unambiguous breach (`ELIG_POLICY_LAPSED`, `ELIG_IDENTITY_MISMATCH`, `REVIEW_AMOUNT_INFLATION`), and check the generator job's `InputArguments` (`uip or jobs get`) carry the pin before you count the run.
- **`3e-run/claims.py`** starts claims with their inputs checked, watches them, shows what the reviewer has at an open gate, and decides it (`--help`). The app has only its empty registration page.
- Five runs prove the block: one clean, four routes. Run the four routes concurrently, after one claim on the new version has passed its first record write.

## Deploying

| Issue | Fix |
|---|---|
| `deploy run` refuses: the package is already deployed | There is one deployment (the first `deploy run`, in `3c` or here, installs it): change it with `deploy upgrade`, and read back that it is still one. `publish --wait` returns while the package is still *Pending*: wait until `deploy config get` succeeds. |
| A case will not start: *Invalid package key format*, *Release key is required* | `uip maestro case process run "<dotted PackageId>" <deploy folder key> --release-key <release GUID> --inputs '{…}'`, the GUID from `uip or processes list --folder-key <deploy key>`. If it answers `unknown_error`, start it as a job: `uip or jobs start <release GUID> --folder-key <deploy key> --input-arguments '<inline JSON>'`. |
| `solution deploy list` does not show your deployment | It is listed under the **parent** folder: `--folder-path ClaimCase-<seat>`. |
| Writes fail on an unauthenticated connection, or a provided process faults *Bucket Not Found* (170002) | The generated config installs copies in `-Deploy`. Before the case's first install, `uip solution deploy config link` the Data Fabric connection to `Shared` and each provided process and bucket to `ClaimCase-<seat>`; `-Deploy` then runs only the case and seven Agents. When `3c` already made the deployment, the links go in with `deploy upgrade --config-file`. |
| You are running the deploy loop for the fifth time by hand | Script it (bump → `solution pack` → `publish --wait` → `deploy upgrade`) and assert: `caseplan.case.bpmn` is in the case nupkg, no `entity` or `app` resource in the package, one deployment `Active` on the new version, and the record (not the job status) shows the write. |

## When a claim does not do what you expected

Read the instance, not the job list: `instance element-executions` is the timeline; filter `instance list` with `--package-id`. **A claim is finished when `uip maestro case instances incidents` is empty too**: status and record can look right over an open incident. **A case job has no log or trace**: read the child job's `Info` (`uip or jobs get`).

| Issue | Fix |
|---|---|
| `uip tasks list` on the deploy folder returns 0 | **The task appears in the folder that holds the app**: list the seat folder. A row names no claim: its `CreatorJobKey` is the case instance id. |
| Completing a gate task yourself (`claims.py decide` does this) | `uip tasks complete <id> --type AppTask --action <Action> --folder-key <seat folder> --data '<the task's data, spread, with the outputs set>'`: `--data` replaces the whole payload, so an omitted field is erased. At claim review `settlementJson` carries `overrides[]`, a reason on each changed line (`contracts/review-task.md`). |
