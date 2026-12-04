# FreshDB tooling and research register

This register records existing accounts and project connections, their verified roles, and the boundaries that prevent accidental production use. A connected tool does not imply that a database is suitable for FreshDB or that a service has a free allowance.

## Current allocation

| Tool / account | FreshDB role | Verified state and limits |
|---|---|---|
| GitHub | Source of truth, issues, PRs, code review and CI | Repository kanarafat54-boop/freshdb is connected through the native GitHub integration. Composio also has two active GitHub connections for the same account; they are duplicates and are not required for current FreshDB work. PRs #1–#4 are open drafts; #4 is stacked on #3's branch chain and must not be merged out of order. |
| Vercel | Git-linked preview deployments for the engineering status site | Project freshdb is connected to this GitHub repository in the Hobby team. Preview deployments for the WP02 and WP03 branches are READY. SSO protection is enabled for deployment URLs. One earlier feature-branch deployment was unexpectedly marked target=production, and freshdb.vercel.app currently aliases that feature-branch deployment. SSO protection remains enabled. Verify and correct the production branch/alias configuration before any production release. |
| GitHub Codespaces | Browser-based development workspace | Devcontainer definition exists; workspace launch/runtime is not yet verified. |
| Docker Compose | Reproducible PostgreSQL 17 reference database | Compose configuration, startup, readiness, SQL smoke test, migrations and disposable cleanup passed in Actions run #4. WP03 adds backup/restore verification; its CI result is pending. |
| Neon | Potential isolated PostgreSQL experimentation | Existing project spring-queen-60246255 has a single unprotected production branch, database neondb, and Neon Auth tables. It is not approved for FreshDB; do not mutate or attach it. No separate FreshDB development project has been created. |
| Supabase | Read-only source-system inventory and comparison | Active project fwbbyowalnfckpmbutcz is Fresh Web Lite production and must remain isolated. A second project is inactive. Neither is a FreshDB development target; do not connect FreshDB migrations or runtime credentials to either. |
| Grafana Cloud | Future FreshDB telemetry and observability | Existing organisation freshtechorg and stack freshtechmanaging are connected. Thirteen built-in datasources are present, including Prometheus, Loki, Tempo and Pyroscope. No FreshDB telemetry source or dashboard has been configured yet; connect once the engine/runtime emits metrics, logs or traces. Grafana's Vercel datasource plugin search result reports an Enterprise-license requirement, so it was not installed on the Hobby/free-first setup. |
| Activepieces | Optional repeatable automation | Existing project Arafat's Project (GPxNI9zi6bJHACqpOoqtw) has zero app connections and zero flows. No FreshDB automation has been enabled. Connect only when a concrete workflow is defined. |
| Composio | Optional cross-service automation | Two active GitHub accounts for the same GitHub identity were verified. No active Neon or Supabase connections were found; the native GitHub and Supabase integrations are already available. Avoid duplicate auth connections. |
| Hugging Face Hub | Discover datasets, models and research spaces | Initial database-benchmark search returned low-relevance/low-activity datasets; no candidate adopted. Search results are discovery leads, not validation. |
| Scite | Peer-reviewed literature and citation-context research | Connected tool previously reported that its account requires an active paid plan or free trial. No literature claims have been attributed to Scite in this baseline. |

## Existing system inventory boundary

The Fresh Web Lite Supabase project is a production system and a source of read-only architectural evidence only. Do not copy production data into FreshDB. Prefer schema metadata, migration names, aggregate workload characteristics, and synthetic fixtures.

The existing Neon project is not a FreshDB development database. Its default branch is unprotected and contains Neon Auth tables. Do not run migrations, create test tables, or change branch protection there as part of this task. A separate development resource would require a distinct project and explicit cost review.

## Integration principles

- GitHub is the code and CI source of truth; Vercel is only the engineering-site preview host, not the database host.
- Grafana should receive FreshDB-owned telemetry only after a test runtime exists. Do not expose production credentials or customer data to monitoring.
- Activepieces and Composio should not duplicate native integrations without a defined workflow.
- Never store credentials in repository files, commit history, PR descriptions, or public logs. Configure secrets directly in the relevant provider after reviewing the exact workflow and scope.

## Research discipline

For each major engine decision, record: question; alternatives; primary sources; implementation/license implications; benchmark method; result; uncertainty; and decision owner. Distinguish peer-reviewed findings, official documentation, implementation observations, and hypotheses. Do not infer production readiness from popularity or a model/dataset search result.
