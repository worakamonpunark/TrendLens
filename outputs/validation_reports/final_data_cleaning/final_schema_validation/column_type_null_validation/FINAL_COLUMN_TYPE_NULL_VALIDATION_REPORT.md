# Final Column, Data Type and NULL Validation Report

## 1. Project Information

- Project: YouTube Trending Video Research
- Database: youtube_research
- Schema: youtube
- Stage: Step 8.6.4 — Final Column, Data Type & NULL Validation
- Generated: 2026-11-29T10:23:58
- Validation scope: Final transformed target datasets
- Validation method: Python-based pre-loading validation
- Status: COMPLETE — SUBSEQUENT VALIDATION REQUIRED

## 2. Executive Summary

The final transformed datasets were validated against
the revised relational database schema.

All 9 target tables and 101
field definitions were covered.

A total of [computed] records and
[computed] data cells were assessed.

All [computed] non-NULL values passed
the defined PostgreSQL-oriented data type rules.

No invalid data type values or required NULL
violations were identified.

These results establish pre-loading column,
data type and nullability readiness, but do not
establish full database loading readiness.

| Metric | Value |
| --- | --- |
| Target Tables | 9.0 |
| Structured Tables | 8.0 |
| Chunk-processed Tables | 1.0 |
| Total Records | 4932237.0 |
| Total Fields | 101.0 |
| PostgreSQL Data Types | 8.0 |
| Data Cells Validated | 68915909.0 |
| Required Fields | 77.0 |
| Nullable Fields | 24.0 |
| SQL NULL Values | 7076426.0 |
| Non-NULL Values | 61839483.0 |
| Overall NULL Rate (%) | 10.2682 |
| Valid Type Values | 61839483.0 |
| Invalid Type Values | 0.0 |
| Valid Type Rate (%) | 100.0 |
| Required NULL Violations | 0.0 |
| Fields Without NULL | 78.0 |
| Partially NULL Fields | 22.0 |
| Fully NULL Fields | 1.0 |
| Passed Table Validations | 9.0 |
| Passed Field Validations | 101.0 |
| Passed Type Validations | 8.0 |
| Table-field Reconciliation Checks | 81.0 |
| Type-field Reconciliation Checks | 8.0 |
| Documented Findings | 18.0 |
| INFO Findings | 10.0 |
| WARNING Findings | 2.0 |
| LIMITATION Findings | 6.0 |
| Core Reports Exported | 52.0 |
| Core Reports Verified | 52.0 |

## 3. Validation Methodology

The validation process consisted of:

1. Validation environment and schema inventory.
2. CSV header and column structure validation.
3. Structured table data type and NULL validation.
4. Chunk-based comments data type and NULL validation.
5. Consolidated field-level validation.
6. Consolidated table-level validation.
7. Schema coverage and nullability reconciliation.
8. PostgreSQL type-level validation.
9. Independent report export verification.

Eight structured tables were processed in memory.

The comments table was processed in chunks of
100,000 records to control memory consumption.

The final comments dataset was covered in 43 chunks.

## 4. Column Structure Validation

All nine target CSV datasets matched the expected
column definitions and column order.

All 101 target field definitions were represented.

No missing or unexpected target columns were identified.

The revised schema includes historical category
observations in both trending_snapshots and
control_snapshots.

## 5. Table-Level Validation Results

| Target Table | Actual Records | Fields Validated | Data Cells Validated | Actual NULL Values | Invalid Type Values | Required NULL Violations | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| categories | 32 | 2 | 64 | 0 | 0 | 0 | PASS |
| channels | 11071 | 6 | 66426 | 4051 | 0 | 0 | PASS |
| videos | 22829 | 15 | 342435 | 6102 | 0 | 0 | PASS |
| channel_snapshots | 11144 | 7 | 78008 | 0 | 0 | 0 | PASS |
| trending_snapshots | 63187 | 18 | 1137366 | 69690 | 0 | 0 | PASS |
| control_snapshots | 3182 | 14 | 44548 | 2316 | 0 | 0 | PASS |
| comments | 4772618 | 14 | 66816652 | 6981536 | 0 | 0 | PASS |
| comment_states | 35538 | 5 | 177690 | 95 | 0 | 0 | PASS |
| control_matches | 12636 | 20 | 252720 | 12636 | 0 | 0 | PASS |

All nine table-level validation results passed.

## 6. PostgreSQL Data Type Validation

Eight PostgreSQL data types were represented.

| PostgreSQL Type | Validated Fields | Data Cells Validated | NULL Values | Valid Type Values | Invalid Type Values | Validation Status |
| --- | --- | --- | --- | --- | --- | --- |
| TEXT | 37 | 34034279 | 3769271 | 30265008 | 0 | PASS |
| INTEGER | 11 | 5048959 | 32597 | 5016362 | 0 | PASS |
| BIGINT | 16 | 9904954 | 33640 | 9871314 | 0 | PASS |
| DOUBLE PRECISION | 11 | 5063366 | 2046583 | 3016783 | 0 | PASS |
| BOOLEAN | 6 | 4915436 | 1194335 | 3721101 | 0 | PASS |
| DATE | 8 | 4923577 | 0 | 4923577 | 0 | PASS |
| TIMESTAMP WITH TIME ZONE | 11 | 5012702 | 0 | 5012702 | 0 | PASS |
| TIMESTAMP WITHOUT TIME ZONE | 1 | 12636 | 0 | 12636 | 0 | PASS |

The observed non-NULL type validation rate was
100.0000%.

Validation was conducted using Python-based rules.

Native PostgreSQL parsing, conversion and COPY
behavior must still be verified during loading.

## 7. NULL and Missingness Validation

The revised schema contains:

- 77 required fields.
- 24 nullable fields.
- [computed] SQL NULL values.
- [computed] non-NULL values.
- 10.2682% overall NULL rate.
- 0 required NULL violations.

All observed NULL values occur in nullable fields.

| Missingness Classification | Fields | Field Share (%) |
| --- | --- | --- |
| NO NULL | 78 | 77.2277 |
| PARTIALLY NULL | 22 | 21.7822 |
| FULLY NULL | 1 | 0.9901 |

The fully NULL field control_matches.search_region
is retained because it is part of the approved
target design and permits NULL values.

No missing values were imputed during this stage.

## 8. Key Field Nullability

The revised schema contains nine primary key
constraints and sixteen foreign key constraints.

There are eighteen primary key field memberships
and sixteen foreign key field memberships.

All primary key fields satisfy the NOT NULL
requirements.

Primary key uniqueness and foreign key referential
integrity remain subject to Step 8.6.5.

## 9. Cross-Report Reconciliation

Field-level, table-level and PostgreSQL type-level
validation results were reconciled.

- Table-field reconciliation: 81 checks passed.
- Type-field reconciliation: 8 checks passed.

The validation results are consistent across
these reporting levels.

## 10. Findings and Remaining Limitations

| Finding ID | Severity | Finding | Status | Follow-up |
| --- | --- | --- | --- | --- |
| CTN-11 | LIMITATION | Type and NULL validation does not establish key uniqueness. | PENDING | Perform final primary key validation in Step 8.6.5. |
| CTN-12 | LIMITATION | Type validation does not establish referential integrity. | PENDING | Perform final foreign key validation in Step 8.6.5. |
| CTN-13 | LIMITATION | Valid data types do not establish business rule compliance. | PENDING | Perform constraint validation in Step 8.6.6. |
| CTN-14 | LIMITATION | Validation was performed using Python-based rules. | PENDING | Verify native PostgreSQL behavior during loading. |
| CTN-15 | WARNING | The revised target schema has not yet been deployed. | PENDING | Complete PostgreSQL schema migration in Step 8.6.7. |
| CTN-16 | WARNING | Previously documented comment publication-date exceptions remain unresolved. | PENDING | Resolve temporal constraint policy before loading. |
| CTN-17 | LIMITATION | The source timezone of control_channel_data_ts has not been confirmed. | PENDING SOURCE CONFIRMATION | Preserve TIMESTAMP WITHOUT TIME ZONE provisionally. |
| CTN-18 | LIMITATION | control_matches.search_region contains no observed non-NULL values. | DOCUMENTED | Preserve the nullable field and document its current analytical limitation. |

The 159 previously documented comment temporal
exceptions remain unresolved at this stage.

The source timezone of control_channel_data_ts
also remains unconfirmed.

## 11. Report Deliverables

Fifty-two core CSV validation reports were exported.

All 52 reports passed independent verification of:

- File existence.
- Column headers and order.
- Record counts.
- Serialized CSV content.
- File size.
- SHA-256 checksum.

Three empty error reports were retained with
their column definitions.

The final Markdown report and supplemental audit
reports document the validation process.

## 12. Final Conclusion

The final transformed target datasets passed
column structure, data type and NULL validation.

Step 8.6.4 can be completed after final deliverable
verification.

The next stage is Step 8.6.5 — Final Primary
and Foreign Key Validation.

No source data files were modified.

No PostgreSQL schema changes or data loading
operations were performed during this stage.
