# Migration strategy

## Scope

The initial migration workflow applies only to the isolated local PostgreSQL reference database. It does not target Fresh Web Lite production.

## Naming

Use ordered, immutable migration names, for example `000001_create_example_table.sql`. Once shared, do not edit an applied migration; add a new migration instead.

## Required review

Every migration should state its purpose, affected objects, expected lock and runtime impact, data transformation, validation queries, and rollback or forward-repair plan. Destructive changes require explicit human review.

## Reconciliation before adoption

Before mapping Fresh Web Lite schema history into FreshDB, collect a read-only inventory of migration files, applied migration records, schema objects, extensions, roles, grants, RLS policies, functions, triggers, and storage dependencies. Reconcile differences and document uncertainty. Do not infer that a migration is safe merely because it exists in source control.

## Production boundary

No production credentials, production data copies, or production migration execution are part of Phase 0. Any later production migration requires a separate reviewed plan, verified backup, restore test, compatibility checks, and explicit authorization.
