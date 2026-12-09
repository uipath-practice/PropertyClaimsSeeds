# Agents

## How it is built here

- Low-code Agents, all seven inside `Build/ClaimCase-<seat>`.
- **The repeatability test**: every Agent that computes a figure runs three times on identical inputs and must match, and each figure is checked against its other copies (claimed amounts against the form, the net against its envelope). A difference is a defect, not noise.
- **Upload at the end**: `uip solution upload Build/ClaimCase-<seat>`. The first upload (or a failed `agent debug`) rewrites the local `.uipx` `SolutionId` to the Studio Web id; keep it.

## What bites

**When an Agent gets a judgement or a figure wrong, change the order and shape of its output, not its wording.** JSON key order is write order: evidence and constraining values before the verdict, derived values after, at every level, and each derived scalar right after its envelope.

| Issue | Fix |
|---|---|
| A prompt edit has no effect in `agent debug` | Debug runs `.agent-builder/agent.json`, which only `uip agent refresh` regenerates: refresh after every edit, before debug or pack. |
| Debug runs fail with HTTP 423, or a job faults *Entrypoint 'agent.json' not found* | Every `agent debug` re-uploads the whole solution: run one at a time. It prints output keys PascalCased (`OutEligibilityChecksJSON`); the job's real names are the `out_*` the case binds. |
| If `agent debug` fails with *no personal robot* | The account has no personal workspace: test the Agents as jobs on the one deployment `3e` later updates (`deploy run --name ClaimCase-<seat> --folder-name ClaimCase-<seat>-Deploy --parent-folder-path ClaimCase-<seat>`, then `uip or jobs start … --input-arguments '<inline JSON>' --wait-for-completion`; a file input also needs `--attachment-id`). In debug or a job, a file input is the whole attachment object a real job returned (`ID`, `FullName`, `MimeType`), never the id alone. |
| Debug or a job refuses its input with HTTP 400 *InputArguments maximum length '10000'* | Give each downstream Agent a view of the upstream envelopes — only the keys it reads — built by the case. |
| An Agent's output arrives downstream as broken JSON | The case's slice guard cut it mid-object. Set each budget from the longest measured output plus headroom, keep every consumer slice at least that budget, and test outputs against it. |
| An unreadable input faults the claim | An Agent returns every field, objects never `null`: an unreadable figure is `-1`, a verdict the escalating value. Test each Agent on a real document of the wrong kind (the claim form as the policy). |
| One planted problem is reported twice, or missed | Each Agent rules on its own §7 checks and **cites** the others' findings, never re-raises them. |
| Agents generated from one spec keep an old prompt | After editing shared text, rebuild **every** Agent and re-run the proof; keep a check that diffs disk against the spec. |
| An Agent's output parses and is still wrong | A template with one sample entry in an array gets copied as a placeholder: show empty arrays and describe the entry in words. |
| A letter breaks the case or quotes a figure nobody decided | The letter Agent returns an **object** (`{subject, body}`), never a JSON string, and copies, never computes (`PDD.md` BR-53): the case formats every amount (`52,215.55 RON`); no Agent converts cents to text. |

## Over-flagging is structural, not a wording problem

**Every clean claim carries a caution, and deleting one check moves it to the next.** A flag carries an unresolved finding only; context goes in observations no condition reads. **Scope the escalation conditions** so one analysis's caution is not another's concern, and **write each §7.9 rule as its application, not a quote** (`BR-73` quoted let a corrosion exclusion deny a burst pipe; *a corroded pipe that bursts is a sudden discharge* covers it).

## An Agent whose verdict routes a claim reports facts; the case concludes

For each check that decides whether a claim reaches a human, the Agent returns the per-item facts the rule reads (credibility: `{quote, fitsClaimedCause}` per sentence of the account) and a case condition concludes. The Agent's own verdict is for the record.
