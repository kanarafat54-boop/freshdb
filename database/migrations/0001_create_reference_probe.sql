-- Disposable reference-environment fixture; this is not the native FreshDB catalog.
CREATE SCHEMA IF NOT EXISTS freshdb_reference;

CREATE TABLE freshdb_reference.migration_probe (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    note TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
