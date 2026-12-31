# The Coded Action App

## How it is built here

- **Fixtures** come from your own Data Fabric records, captured while each gate's task is open. They are development-only and never shipped.
- **The four local states** your operator checks, at `http://127.0.0.1:<port>`: `?gate=eligibility`, `?gate=eligibility&state=decided`, `?gate=review`, `?gate=review&state=decided`, the decided review carrying a real settlement override.
- **Redeploy the app alone**: `pack` → `publish -t Action` → `deploy --folder-key <seat folder key> --client-id <the shared registration>` (`CONFIG.md`, *The Coded Action App signs in through a shared registration*). The solution and the case stay untouched.
- **Write-back proof, once per gate, without a browser**: raise a fresh claim, `uip tasks complete` its task, read the record back. A task decided before a fix proves nothing (`contracts/review-task.md`).
- **For your operator**: one fresh claim parked at each gate, task ids in `PROGRESS.md`.

## What bites

**Park a task at each gate before you write a line.** Capture your fixtures from those live records: an open gate's record differs from a closed one's (`decisionJson` is the bare recommendation while claim review is open, `{recommendation, outcome}` after it, `contracts/claim-entity.md`).

**Build a local Action Center stand-in before the screens.** Serve the app in an iframe with `?basedomain=<the stand-in's origin>`, the only origin `@uipath/coded-action-app` talks to. The app sends `AC.init`, the host answers `AC.loadApp` with the task; then come `AC.dataChanged`, `AC.complete` (answer `AC.completeResponse`), `AC.displayMessage`, `AC.error`. Check each `AC.complete` payload: **spread the current payload first, then write the contract's names**, and **omit an empty output rather than send `""`**, which clears the column.

**Keep the outcome buttons enabled.** The skill's template disables them until the reason is written (`disabled={!isFormValid}`), which fails the layout's reachability rule. When a press is not ready, move focus to the reason field and announce it (`role="alert"`).

| Issue | Fix |
|---|---|
| An override pays the wrong amount, or is lost | Refuse an amount with a decimal comma (`95,50` read as 9,550). A draft keeps every change as typed, finished or not. Lines under one sublimit may not exceed it together. |
| One payload field of the wrong type blanks the page, buttons included | Check that a value is a list before reading it as one, and put an error boundary around the whole page as well as each panel. |
| A PDF does not show | The host blocks `<embed>` and `<iframe>`: use `@uipath/ui-widgets-pdf-viewer`. Its stylesheet resets `body` and `dialog`; set yours back. |
| `uip tasks list` shows every task with `Data: null` | The list never carries payloads; `uip tasks get <id>` does. |
| The skill interviews you for a new app | Skip its pre-flight: `CONFIG.md`, `contracts/review-task.md`, `layout.md` and `brand.md` answer every question, and the app exists. |
| `app.config.json` lost `deploymentId` after a republish | `publish` rewrites it without one. Take the action-app id from `uip maestro case registry pull -f`, the version from the deploy's output. |
