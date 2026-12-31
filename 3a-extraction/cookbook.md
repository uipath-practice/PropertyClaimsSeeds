# Extraction

## How it is built here

- **Two claims**: run `Retrieve Property Claim` with two different `in_ProfileId` values (two random draws can be the same claimant), then `Extract Claim Data (IXP)` on each form (`contracts/provided-processes.md` has both argument lists).
- **Six field groups**: `Claim`, `ClaimClaimant`, `ClaimProperty`, `ClaimIncident`, `ClaimDamageInventory`, `ClaimClaimTotals`; the damage inventory repeats one row per item. Key spellings come from the live result, never the form's labels (`TypeOfIncident`).
- **The gate**: save one payload and run `python3 3a-extraction/check_extraction_keys.py <payload.json>`; it walks every path `sdd.md` and `caseplan.case` read. Run it again after every case plan edit that touches the claim data. A `NOTE` is an expression it could not follow: when a script reads the form, run that script on the payload instead.

## What bites

| Issue | Fix |
|---|---|
| About one form in a hundred comes back with both dates read month first, and a late claim then settles | The claimant's account states the loss date: when it shows the swap, turn both dates round; test it on a payload with swapped dates. |
| `uip ixp deployments list` returns `[]` | Nothing is missing: the provided automation is pinned to the project, tag and model in its own workflow and needs no deployment. Two successful extractions are the proof; record the project and `live` tag from `CONFIG.md`. |
