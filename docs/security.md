# Security baseline

- Never commit credentials, access tokens, private keys, connection strings, or production exports.
- Keep `.env` local; commit only `.env.example` with disposable placeholders.
- Use synthetic data in local development and tests.
- Bind the local PostgreSQL port to loopback, not all network interfaces.
- Use separate least-privilege identities for future services and automation.
- Do not give autonomous agents production database credentials or destructive production permissions.
- Review SQL migrations for privilege changes, data loss, lock duration, and rollback feasibility.
- Require backups and a tested restore before any future production migration proposal.
- Record security assumptions and unresolved risks; do not describe an advisory as a confirmed exploit without evidence.
