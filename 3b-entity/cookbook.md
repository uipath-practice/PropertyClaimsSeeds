# The Data Fabric entity

## How it is built here

- The entity is **folder-scoped, in your seat folder**, never tenant level (`CONFIG.md`, *The claim entity*).
- From `contracts/claim-entity.md` read the five column tables and the casing rule; the rest of that file is for `3d`.
- **One create, from a file**, with `lengthLimit` set on every text column.

## What bites

| Issue | Fix |
|---|---|
| A long-text column created without `lengthLimit` holds 200 characters | `MULTILINE_TEXT` defaults to 200 and nothing errors until the first longer write. Set `lengthLimit` on every text column from `contracts/claim-entity.md`. |
| `entities get` shows limits you never set | `LengthLimit` 1000 on `DATE`, `DATETIME_WITH_TZ` and `DECIMAL`, 100 on `BOOLEAN`, `MaxValue` on `DECIMAL`, and six unmarked system fields: platform defaults, not drift. |
| A record read is missing columns | A column never written is absent, not `null`; read absent and empty alike. |
