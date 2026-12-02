# Agents

## How it is built here

- Low-code Agents, all seven inside `Build/ClaimCase-<seat>`.
- **The repeatability test**: three runs on identical inputs, the numbers compared, and each figure checked against its other copies: claimed amounts against the form, the net against the envelope it is copied from (the row below).
- **Upload at the end**: `uip solution upload Build/ClaimCase-<seat>`. Everything you build is local until then. The first upload rewrites the local `.uipx` `SolutionId` to the Studio Web id; keep it.

## What bites

**When an Agent gets a judgement or a figure wrong, change the order and shape of its output, not its wording** — make it write the evidence before the conclusion (rows below). After every edit to `agent.json`, run `uip agent refresh` before `uip agent debug`: debug uploads `.agent-builder/agent.json`, which only refresh regenerates.

| Issue | Fix |
|---|---|
| A file-reading Agent has to be tested on a real file | Pass the **job-attachment object** a real job returned, whole, as the input — `{"ID": …, "FullName": "HO-41417123.pdf", "MimeType": "application/pdf", "Metadata": {}}` from `out_PolicyPDF` — and `uip agent debug` runs Analyze Files on the real PDF (`uipath-agents`, `debug.md`, *attachments*). Feed the file-less Agents a real prior output. The test is not waivable. |
| `agent debug` returns `OutClaimSummaryJSON` where the Agent emits `out_ClaimSummaryJSON` | `debug` PascalCases the output keys it prints. Bind the names in `agent.json`, never the ones `debug` shows. |
| A second `agent debug` fails with HTTP 500 | Two debug runs at once collide. Test Agents one at a time. |
| `agent debug` fails every time with `unknown_error` / *Response returned an error code*, after the upload succeeds | Debug starts its job in your **personal workspace**, and an account without one gets a 404 the CLI hides (`NODE_DEBUG=fetch` shows `GetPersonalWorkspace` → 404; with one but no serverless machine it is `409 … 4309`). **Test the Agents as jobs instead**: `uip solution pack` → `publish` → `deploy run --name ClaimCase-<seat> --folder-name ClaimCase-<seat>-Deploy --parent-folder-path ClaimCase-<seat>`, then each Agent with `uip or jobs start <release key> --folder-key <-Deploy folder key> --input-arguments <file> --wait-for-completion`. This is the one deployment: `3e` updates it in place with `deploy run --config-file … --name ClaimCase-<seat> --yes`, adding the links its cookbook lists. |
| A verdict the case compares as a string carries extra words (`"Late with justification: filed 84 days …"`) | A scalar described as *exactly as in the checks* does not hold. Give every verdict scalar a JSON-schema `enum` of its allowed values, and put the reason in its envelope. |
| An Agent's output arrives downstream as broken JSON | Nothing enforces an Agent's output size; the case's slice guard cuts it mid-object. Check every output against its stated budget in the test, before the case consumes it (`contracts/claim-entity.md`, *Two budgets*). |
| A number is right once and wrong on the next run, or two fields of one envelope disagree | Run every Agent that computes a figure **at least three times on identical inputs** and assert the numbers match. In the same test, assert each figure against its other copies: claimed amounts against the form, the net against the envelope it is copied from, totals against the coverage lines. A difference is a defect, not noise; a single run hides it until a live claim pays the wrong amount. |
| An unreadable input ends the Agent in an error and faults the claim | An Agent always returns every field. A figure it cannot read is `-1`, a verdict it cannot reach is the escalating value, and either routes the claim to a human. Test each Agent once on a deliberately unreadable input: a real document of the wrong kind (the claim form passed as the policy). A made-up attachment id fails in the platform before the Agent runs and proves nothing. |
| Seven Agents fail the same way | They share a shape: prove one end to end on a real claim before building the other six. |
| A number is wrong and prompt revisions have not moved it | A low-code Agent writes its whole output in one call: **JSON key order is write order, and each key is committed before the next.** A verdict written first is one the reasoning then bends to fit. Order every envelope so a value that constrains another comes before it and a derived value after, at every level of nesting; put each derived scalar output right after the envelope it is copied from, and bind the case to the scalar. |
| One planted problem is reported twice, or missed while a neighbour flags something | A component ruled on a fact another owns — credibility on the claimed-to-assessed ratio (the settlement's check) or on the filing gap (screening's, already decided by a human) — or declined to rule on its own. Each Agent rules on its own §7 checks and **cites** the others' findings, never re-raises them. |
| A check now returns Fail and the claim still settles | Tell the decision Agent which failing checks are its own escalate or deny conditions — a failing peril classification **is** *coverage is disputed*. Re-run the aimed claim through the case after every detection fix. |
| Agents generated from one spec keep an old prompt | Shared text lives once in the spec and seven times on disk. After editing it, rebuild **every** Agent, `uip agent refresh` each one, and re-run the proof; keep a check that diffs disk against spec. A debug run whose output ignores your edit is measuring the old copy. |
| A payload column holds invalid JSON on one claim in twenty | The form's blank fifth damage row: an Agent transcribing the schedule emits a trailing comma or an unclosed array on it. Tell it to skip empty rows, and parse every JSON output before you bind it. |
| An Agent's output parses and is still wrong | A JSON template that shows one sample entry inside an array gets copied as a placeholder entry: show empty arrays and describe the entry in words. A repeated key (`{"reads":{…},"reads":null}`) parses with the last one winning and loses the first silently — test for the keys you expect, not only that it parses. |
| An Agent refuses to start: `AGENT_STARTUP.INPUT_VALIDATION_ERROR` on a list input | An input that carries a list (the damage inventory, the prior claims) is an **array** schema, not an object wrapping one. Declare it as the array the case passes. |
| An input or output schema with a nullable type (`"type": ["string", "null"]`) is refused | Type arrays are not accepted. Make the field optional, and say in the prompt what an absent value means. |
| A clean claim reaches a human on a flag that is not a finding | **A flag carries an unresolved finding and nothing else.** Context the reviewer should see (a ratio inside tolerance, an earlier claim that changes nothing) goes in the Agent's observations, which no condition reads. |
| The case's slice guard cuts an output you sized by guess | Set each output's budget from **measured** outputs: the longest of the real runs you tested, plus headroom, written beside the budget in `sdd.md`. |
| A case stalls after the decision on the letter Agent's output | The letter Agent returns an **object** (`{subject, body}`), never a JSON string with the letter inside: one unescaped newline in that string makes it unparseable. |
| A letter quotes a sum, a balance or a date nobody decided | **The letter copies, it never computes** (`PDD.md` BR-53). Give the letter Agent each figure already formatted by the case (`52,215.55 RON`) and the decision source, and tell it to quote them unchanged. |
| `uip agent init` created an evaluation set the contract does not have | Delete it; `uip agent validate` still passes with none. |
| A wait on your own background runs never ends | `pgrep -f "<script>"` matches the waiting shell's own command line. Wait on the pid you captured (`$!`) or on a file the run writes when it finishes. |
| Everything flags something on every claim | See below. This is the one that decides whether anything can ever settle. |

## Over-flagging is structural, not a wording problem

**Every clean claim comes back carrying a caution, and deleting the offending check moves it to the neighbouring one** — the behaviour is one caution per analysis, so wording alone never reaches a silent clean claim. Two things do:

- **Scope the escalation conditions** so a caution one analysis raises is not read as another's concern — a settlement warning is not *coverage is ambiguous*.
- **Write each §7.9 rule as its application, not as a quote.** `BR-73` quoted verbatim did not fire and a clean claim was denied on a corrosion exclusion; stated as the specific over-flag it exists to stop, the same claim approved.

A silent clean claim — nothing flagged anywhere, settled with no human — is reachable.

## An Agent whose verdict routes a claim reports facts; the case concludes

For each check that decides whether a claim reaches a human, have the Agent return the per-item facts the rule reads — one entry per statement, line or document fact, each with its finding (for credibility: `{quote, fitsClaimedCause}` per sentence of the claimant's account) — and write the conclusion as a case condition over those entries. The Agent still records its own verdict for the record and the screen; the route is the case's. A conclusion left to the prompt is the one that takes three verify cycles to hold.
