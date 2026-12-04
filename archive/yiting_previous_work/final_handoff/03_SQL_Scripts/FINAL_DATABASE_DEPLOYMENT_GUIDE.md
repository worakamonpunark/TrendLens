# Final PostgreSQL Database Deployment Guide

## 1. Database Environment

- Database: youtube_research
- Schema: youtube
- PostgreSQL version: 18.6 (Postgres.app)
- Encoding: UTF8
- Timezone: America/New_York

## 2. Final Database Structure

| Component | Count |
|---|---:|
| Tables | 9 |
| Columns | 101 |
| Primary keys | 9 |
| Foreign keys | 16 |
| Required columns | 77 |
| Nullable columns | 24 |
| CHECK constraints | 45 |
| Supporting indexes | 18 |
| Total indexes | 27 |
| Total logical constraints | 147 |

## 3. Deployment Options

### Option A: Existing Original Project Database

Use the approved migration script:

../04_final_schema_migration.sql

The migration is intended for the original empty schema.
It must not be rerun after successful migration.

The notebook migration workflow additionally verifies
the complete revised schema before committing.

### Option B: Fresh Database Deployment

Create a new PostgreSQL database using UTF8 encoding.
Connect to the new database and configure the timezone
as America/New_York.

Execute the following scripts in order:

1. 01_create_tables.sql
2. 02_create_constraints.sql
3. 03_create_indexes.sql

The target youtube schema must not already exist.

Example commands from the final_schema directory:

    psql -X -v ON_ERROR_STOP=1 -d NEW_DATABASE -f 01_create_tables.sql
    psql -X -v ON_ERROR_STOP=1 -d NEW_DATABASE -f 02_create_constraints.sql
    psql -X -v ON_ERROR_STOP=1 -d NEW_DATABASE -f 03_create_indexes.sql

Replace NEW_DATABASE with the intended new database name.

Each script uses its own transaction.
Stop if any script fails.

## 4. Approved Schema Revisions

### SR-01: Comments Primary Key

The revised comments primary key is:

(comment_id, source, extraction_date)

This preserves repeated observations across collection
sources and dates.

### SR-02: Temporal Diagnostic Policy

The strict comment publication date CHECK was removed
following explicit project approval.

Original extraction dates and publication timestamps
are preserved.

The underlying cause of the temporal exceptions remains
unconfirmed.

### SR-03: Historical Category Preservation

The trending_snapshots and control_snapshots tables
include observed_category_id as a required integer
foreign key referencing categories.category_id.

Both foreign keys have supporting indexes.

## 5. Data Loading

Load the final validated datasets using PostgreSQL COPY
in the following order:

1. categories
2. channels
3. videos
4. channel_snapshots
5. trending_snapshots
6. control_snapshots
7. comments
8. comment_states
9. control_matches

Expected total records: 4,376,893.

All mandatory constraints must remain active.

## 6. Post-load Temporal Diagnostics

Execute:

04_temporal_diagnostic_validation.sql

Expected historical exceptions:

- Trending video temporal exceptions: 1
- Comment temporal exceptions: 159
- Total temporal exceptions: 160

Exception counts and identities must be reconciled
against the validated source exception reports.

Unexpected exceptions require investigation.

## 7. Source Limitations

- Actual comment retrieval timestamps are unavailable.
- The cause of the temporal exceptions is unconfirmed.
- The timezone of control_channel_data_ts is unconfirmed.
- Historical control eligibility has not been independently
  reconstructed.

## 8. Deployment Verification Scope

The final scripts were generated from the committed,
verified PostgreSQL schema.

Independent execution of these scripts in a fresh database
has not yet been performed.

The migration itself was executed and verified in the
existing project database.

No research data was loaded during schema migration.
