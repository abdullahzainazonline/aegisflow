---
name: db-migration-auditor
description: Audit SQL database migrations for destructive operations, missing indexes, table-locking DDL, and unsafe defaults, and generate zero-downtime rollout and rollback plans.
---

# Database Migration Auditor

Use this skill when the user asks to review SQL migration files (PostgreSQL, MySQL, SQLite, Alembic, Prisma) before deploying to production.

## Workflow

1. **Analyze Migration DDL**
   - Execute `python scripts/audit_sql.py <migration_file_or_dir>` to flag:
     - Destructive statements (`DROP TABLE`, `DROP COLUMN`, `TRUNCATE`)
     - Missing `WHERE` clauses on `DELETE` / `UPDATE`
     - Potentially locking `ALTER TABLE ... ADD COLUMN ... NOT NULL` without defaults
     - Missing `CONCURRENTLY` on PostgreSQL `CREATE INDEX`

2. **Prepare Rollout & Rollback Plan**
   - Populate `templates/migration_plan.md` with expand-and-contract steps, estimated lock impact, and verified down-migration commands.

3. **Report Findings**
   - Present severity-ranked risks (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with file paths, line numbers, and safe zero-downtime alternatives.
