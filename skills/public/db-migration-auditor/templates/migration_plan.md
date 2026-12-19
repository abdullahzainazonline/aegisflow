# Migration Rollout & Rollback Plan

- **Migration ID:** `<YYYYMMDD_description>`
- **Database Engine:** PostgreSQL | MySQL | SQLite
- **Estimated Lock Impact:** None | Metadata Only | Table Rewrite

## Pre-Flight Checklist

- [ ] Backup / snapshot verified
- [ ] Tested on staging dataset matching production scale
- [ ] Application code compatible with both pre- and post-migration schemas

## Expand-and-Contract Steps

1. **Expand:** Add nullable columns or concurrent indexes.
2. **Backfill:** Populate new fields in bounded batches with throttling.
3. **Switch:** Update application reads/writes to use the new schema.
4. **Contract:** Drop deprecated columns/tables in a separate release.

## Rollback SQL

```sql
-- Paste verified reversible DDL statements here
```
