# Backup and restore baseline

The Phase 0 local database is disposable. This document establishes the validation standard for later environments.

A backup is not considered reliable until it has been restored into a separate clean database and validated. Record the database version, backup format, creation time, checksum, restore command, restore duration, validation results, and known omissions.

Future environment procedures must define retention, encryption, access control, off-site storage, recovery point objective (RPO), recovery time objective (RTO), and periodic restore drills.

Never use a local Docker volume as the only backup. Never run cleanup commands against a shared or production environment without explicit review.
