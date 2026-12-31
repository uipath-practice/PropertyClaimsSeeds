# The Process App

## How it is built here

- At `Build/property-claims-<seat>/`. Use `uipath-coded-apps`' **web-app** path, not the action-app path or its dashboard generator. Sign-in uses the shared registration in `CONFIG.md`: `uipath.json`'s `scope` is exactly its list (one more fails every call with `invalid_scope`); skip the skill's pre-flight.
- **The design** goes in `6-process-app/design.md`: each screen, what it shows, from which column or call, and the map from the record's status words to a handler's labels. About ten lines a screen.
- **The claim screen**: import it from `Build/claim-review-<seat>/src` by an alias, with its stylesheet. If the Action App's `App.tsx` is the screen, first extract it there as a component taking the task (or none), a data source and a complete callback. Completing its controls completes the task with `contracts/review-task.md`'s payload.
- **Reconcile before the first publish**: `uip df records list`, then run the app's own aggregation over those rows. A signed-in browser is your operator's.
- **Ship** as a Web app (no `-t Action`): `deploy --folder-key <seat folder key> --client-id <the shared registration>`.

## What bites

| Issue | Fix |
|---|---|
| The deployed app's sign-in bounces to `localhost:5173` | The template applies `@uipath/coded-apps-dev` to the build too. Apply it to `serve` only (`{ ...uipathCodedApps(), apply: 'serve' }`) and fail the build if `localhost` appears in `dist/`. |
| Local sign-in fails, or the dev server comes up on `5174` | `http://localhost:5173` is the only local redirect the registration knows. Free the port and start with `--strictPort`. |
| The first click on a link reloads the deployed app | The platform sets `<base href="/<app>/">` and serves the page at `/<app>`: replace the address with the base path before rendering. Run your checks on the deployed page too. |
| A portal link opens the wrong tenant or 404s | Deployed, `uipath:tenant-name` holds the tenant **GUID**. Build portal links from `CONFIG.md`'s organization and tenant names. |
| *Invalid hook call* after importing the shared claim view | Its bare imports resolve against the other app's `node_modules`. Resolve every bare import from the shared tree to this app's copy (one `resolveId` plugin, or aliases). |
| A claim page is signed out | The shared view's SDK module builds its own `new UiPath()`. Point it at this app's session (resolver redirect or a session hook). |
| The *Decide as* list is empty | `Tasks.getUsers` returns cloud sign-ins as `DirectoryUser`, not `User`; keep both. Assign the task to the chosen handler, then complete it: Action Center accepts a decision only from the assignee. |
| The stage strip shows an *Undefined* stage, or several current ones | `getStages` returns an unnamed entry and keeps finished stages *in progress*. Let the record's `status` decide the current stage. A task that has not run holds a word where its start time should be: accept only a real date. |
| A pending task has no `recordId` / `claimId` | `Tasks.getAll` rows carry no `data`. Hydrate each with `getById` and join on `claimId`, never on title or timing. |
| A label reads like a debug dump, or a failed send looks sent | Follow `3f-validation/layout.md`, *Rules that are not optional*; show why a decision was not sent beside the buttons. |
