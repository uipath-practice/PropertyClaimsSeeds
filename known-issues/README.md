# Known issues

Upstream defects you will meet, by **behaviour**: what you see and what to do instead. Read [`cli-commands.md`](cli-commands.md) before you debug anything, and before you believe an empty `list`.

**Before block 1, set up your machine**: a sandboxed agent shell, the local sign-in port and every Windows trap are in [`../CONFIG.md`](../CONFIG.md), *Your machine* and *Windows*.

**A command refused is one of three things.** Your agent's harness declined it (its message names a policy or an approval, and `uip` never ran): ask your operator. The CLI is not signed in: `uip login status` from your seat folder, and log in again only if it says so. The platform refused the resource (`403`, *Missing permissions*, or `uip or folders list --all` without your seat folder): a grant is missing, and it is your operator's.

**An entry here wrong, or fixed upstream?** Log it.
