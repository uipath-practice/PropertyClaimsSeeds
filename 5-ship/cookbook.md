# Hand over

## How it is built here

- **Pins in `PROGRESS.md`**: the deployment name, the package name and version, both folder keys (seat and `-Deploy`), the case release key and the Coded Action App's deployed version; never the deployment's `Key`, which rotates.
- **As built**: read each condition inside each rule against what runs. A condition, script or prompt that narrows one goes in as a *Design Feedback to PDD* row **and** an *Action Required* row. The *As Built* section states the pins and each known limitation with the change it needs; every task in `tasks.md` is `[x]` or says why not.
- **The runbook** names what has to exist first: the six RPA processes, the shared IXP project, the Data Fabric entity, the shared connection. Its scorecard: each planted problem caught or missed, the clean-claim referral rate against SC5, the next fix for every open failure.

## What bites

| Issue | Fix |
|---|---|
| The published package differs from the one you packed | The service rearranges the outer package. Compare the case and Agent packages inside it, by name and content. |
| You cannot read the Coded Action App's deployed version | `uip codedapp validate --path-name <app>` reads the live deployment; `uip or packages list --search <app>` only what was published. |
| Promotion would resolve the retrievals to an empty folder | Each provided-automation resource carries this tenant's three bucket keys and the seat folder key as literals; only a per-environment `--config-file` remaps them, so name the three keys in the runbook. The compiled plan also holds the entity id, the connection id, the seat folder key and the owner's email as literals: promotion regenerates it against the target. Promotion is described, never run (`CONFIG.md`, *Deploying*). |
| The runbook's *known-broken* list has nothing about tomorrow | A connector's parameter names can move under a deployed case and fault every claim at its first record write. Name the diagnosis (`uip is resources describe`) and the recovery: fix, redeploy, start the claim again. |
