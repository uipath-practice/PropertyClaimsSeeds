# Commands that fail while the thing they describe is fine

Each was met in a real build; the command is wrong, not your solution. These cross every block; a trap that belongs to one block is in that block's `cookbook.md`.

## `--folder-key` takes a GUID, and a folder *name* fails silently

`uip or processes list --folder-key ClaimCase-07` does not error: it returns a tenant-wide, paginated list with `HasMore: true`. Pass the GUID from `uip or folders list --all` (`--all` or the seat folder is missing), matched on the exact name: `--name` is a *contains* match, so `ClaimCase-07` also returns `ClaimCase-07-Deploy`.

## Reading what came back

`uip df records query` filters take a field's own camelCase name (`claimId`), although every read prints it PascalCased. `uip or jobs get` needs no folder; with `--folder-key` it can return no data. `[WARN]` lines can precede the JSON (`solution upload` on stdout, `maestro case spec` on stderr): parse from the first `{`, and keep `2>&1` out of a redirect you parse.

## `attachments download` does not exit

`uip or attachments download <id> -d <file path>` writes the file and can then hang (with a directory it always does). Run it in the background, wait for the file to end `%%EOF`, and stop the process.

## Instances and jobs that stop moving

| Issue | Fix |
|---|---|
| `instance migrate` answers a generic `400` | The instance is still `Pausing`. Resume it, wait for `Running`, then migrate. |
| A records or correspondence query returns exactly 50 rows | It pages at 50. Read the next page until it comes back short. |
| A claim faults on an Agent task with `LLM provider returned HTTP 500`, `Serverless.Runtime.JobExecutionTimeout` or *Agent output did not match the expected schema* | Transient, not your build. `uip maestro case instance retry <instance id> --folder-key <-Deploy folder key>` reruns the task and the claim carries on. |
| A claim ran with the wrong inputs | `jobs list` shows no `InputArguments`; read them back with `jobs get <key>` after starting a claim. |
| Orchestrator lists case jobs as `Running` for claims that finished | Read `uip maestro case instances list`, not the jobs list, for a case's state. An uninstall refuses them (`[2824] Jobs are not in final state`): stop them first. A gate task of a cancelled instance stays `Pending`; deciding it moves nothing. |
