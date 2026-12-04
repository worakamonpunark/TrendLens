# YouTube Research Database - Final Handoff

## Project Status

Database engineering and restoration verification are
complete, subject to documented data limitations.

The validated PostgreSQL database is ready for
downstream analytical development.

## Quick Start

For team members who only need the research database:

1. Download 01_Database_Backup.
2. Download 07_User_Guide.
3. Open DATABASE_RESTORATION_GUIDE.md.
4. Verify the backup checksum.
5. Restore the archive into a new PostgreSQL database.
6. Read ANALYTICAL_HANDOFF.md.
7. Use STARTER_ANALYTICAL_QUERIES.sql for exploration.

The validated CSV datasets are not required when
restoring the complete database archive.

## Package Structure

| Directory | Contents |
|---|---|
| 01_Database_Backup | Verified database archive and checksum |
| 02_Database_Design | Final schema, ERD and design documentation |
| 03_SQL_Scripts | Final PostgreSQL deployment scripts |
| 04_Validated_Datasets | Nine validated relational datasets |
| 05_Validation_Reports | Final validation and restoration evidence |
| 06_Implementation_Notebooks | Database engineering notebooks |
| 07_User_Guide | Restoration, usage and analytical documentation |

## Database Summary

| Metric | Value |
|---|---:|
| Tables | 9 |
| Columns | 101 |
| Research records | 4,932,237 |
| Constraints | 147 |
| Indexes | 27 |
| Reconciled field values | 68,915,909 |
| Unmatched restoration records | 0 |
| Documented temporal exceptions | 160 |

## Reproducibility

The verified database archive is the recommended method
for reconstructing the research database.

The CSV files and SQL scripts provide an alternative
reconstruction route.

Historical notebooks and reports retain original local
paths and development evidence.

Adjust local paths and database connection settings
before attempting to rerun notebooks.

Some notebooks contain database creation, migration,
loading and restoration operations.

Do not execute all notebooks against an already restored
database without reviewing their intended sequence.

The deliverable manifest records file sizes and SHA-256
checksums for registered package contents.

## Validation Limitations

- Cross-platform restoration has not been independently tested.
- Fresh standalone SQL deployment has not been independently tested.
- Documented temporal exceptions remain in the data.
- Analytical coverage and missingness limitations apply.

See the final validation reports and analytical handoff
for additional details.
