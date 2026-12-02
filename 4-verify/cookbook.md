# Verify

## How it is built here

- **The answer key** is the file in the `Claims` bucket that `contracts/provided-processes.md` names. Its `Gateways` names the gates the planted problem opens **before any human answers**; a failed policy, identity, address or coverage check the eligibility reviewer proceeds past also opens claim review (`PDD.md` BR-40), while a late filing they proceed is a granted exception (§5.7).
- **The letter** is the claim's row in the tenant-level `ClaimCorrespondence` entity, not the job log. Read the paid figure from `decisionJson.outcome` against `status`, never from `settlementJson`. Score each letter against the key's `LetterMustMention`.
- **Same claimant, same cent**: the case mints its claim reference per instance, so reproducibility is two clean runs of one `profileId` (`claims-profile-01` … `12`) with one `seed`. Compare every figure, not the prose; a figure that differs is the Agent's.
- **A cycle** is one whole batch, every fix it shows, one redeploy. A case plan change reaches only instances started after the redeploy; never deploy into a running batch.
- **After the third redeploy**, run the batch you score and stop fixing, whatever it shows: `5-ship` reports what is still open.
- **A failure no injector plants is a false positive**: it costs a human review on every clean claim.

## What bites

| Issue | Fix |
|---|---|
| A claim faulted on an Agent task during a batch | Transient (`known-issues/cli-commands.md`, *Instances and jobs that stop moving*): retry the instance and score it, unless it repeats on the same task. |
| A scored claim has no letter row | Read the `Client Notification` job log first: it can log the letter, fail the row on a Data Service error, and still report Successful. |
| You need the injector ids | One `Retrieve Property Claim` job with `in_Discrepancy` = `LIST_ME` faults in seconds and lists them, without a case instance. |
| An aimed run's answer key says nothing was planted | `auto-settle` silently drops a problem id. Pair `ELIG_*` with `eligibility-fail`, `REVIEW_*` with `review-fail`, and read the key's `AppliedDiscrepancies` before counting the run. |
| Two prompt revisions have not moved the number | A prompt governs what an Agent reports, not what it concludes. Where the conclusion decides whether a claim reaches a human, put it in a case condition. |

## Make each of the three cycles count

- **Prove an Agent fix on what the case sent before you spend a batch**: `python3 4-verify/agent_inputs.py --deploy-folder-key <deploy folder> --agent <Agent> --instance <instance> --out in.json`, then run the Agent as a job on it (`3c-agents/cookbook.md`).
- **Regenerate each failing claim from the seed its key records** for the before-and-after, and give the rest of the batch fresh seeds.
- **Measure detection and restraint on the same batch**: closing a false escalation can send a missed problem straight through.
