# Extraction

## How it is built here

- **Two claims**: run `Retrieve Property Claim` with two different `in_ProfileId` values (two random draws can be the same claimant), then `Extract Claim Data (IXP)` on each form (`contracts/provided-processes.md` has both argument lists).
- **Six field groups**: `Claim`, `ClaimClaimant`, `ClaimProperty`, `ClaimIncident`, `ClaimDamageInventory`, `ClaimClaimTotals`; the damage inventory repeats one row per item. Key spellings come from the live result, never the form's labels (`TypeOfIncident`).
- **The gate**: save one payload and run `python3 3a-extraction/check_extraction_keys.py <payload.json>`; it walks every path `sdd.md` and `caseplan.case` read. Run it again after every case plan edit that touches the claim data. A `NOTE` is an expression it could not follow; check that one by hand.

## What bites

| Issue | Fix |
|---|---|
| `uip ixp deployments list` returns `[]`, or `list-models` / `projects list` cannot see the shared project | Nothing is missing: the provided automation is pinned to the project, tag and model in its own workflow and needs no deployment. Two successful extractions are the proof; record the project and `live` tag from `CONFIG.md`. |
