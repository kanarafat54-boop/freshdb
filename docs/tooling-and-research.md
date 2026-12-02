# FreshDB tooling and research register

This register records how existing connected services are used and where their limits matter. A connector being present does not mean its service is suitable for every task or that it has a usable free allowance.

## Current allocation

| Tool | FreshDB role | Current evidence / limitation |
|---|---|---|
| GitHub | Private source of truth, issues, PRs, code review, CI | `kanarafat54-boop/freshdb` exists; Phase 0 work is in draft PR #1. |
| GitHub Codespaces | Browser-based development workspace | Devcontainer definition added; it has not yet been launched or runtime-tested. |
| Docker Compose | Reproducible local reference database | Configuration committed; container startup has not yet been tested. |
| Neon | Isolated PostgreSQL experiments and branch-based test environments | Existing project `spring-queen-60246255` has one default `production` branch, unprotected, containing Neon Auth tables. Do not repurpose or mutate it. Create a clearly named isolated development project/branch only after cost and isolation are understood. |
| Supabase | Read-only source-system inventory and comparison | Production project `fwbbyowalnfckpmbutcz` remains unchanged. Latest connector read showed migration history through `20261201160058`; extensions inventory is available for compatibility mapping. |
| Hugging Face Hub | Discover datasets, models, and research spaces; later remote evaluation if useful | Initial broad database-benchmark search returned low-relevance/low-activity datasets; no candidate adopted. Search results are discovery leads, not validation. |
| Scite | Peer-reviewed literature and citation-context research | Connected tool currently rejects calls because its account requires an active paid plan or free trial. No literature claims have been attributed to Scite in this baseline. |
| Composio / Activepieces | Optional cross-service automation | Use only when a specific repeatable workflow is defined; do not duplicate already-working native GitHub, Supabase, or Neon connectors. |
| Grafana Cloud | Later metrics, logs, and operational observability | Introduce when the prototype has measurable workloads and telemetry; avoid premature always-on spend. |

## Existing system inventory boundary

The Fresh Web Lite Supabase project is a production system and a source of read-only architectural evidence only. Do not copy production data into FreshDB. Prefer schema metadata, migration names, aggregate workload characteristics, and synthetic fixtures.

The existing Neon project is not a FreshDB development database. Its default branch is unprotected and contains Neon Auth tables. Do not run migrations, create test tables, or change branch protection there as part of this task.

## Research discipline

For each major engine decision, record: question; alternatives; primary sources; implementation/license implications; benchmark method; result; uncertainty; and decision owner. Distinguish peer-reviewed findings, official documentation, implementation observations, and hypotheses. Do not infer production readiness from popularity or a model/dataset search result.
