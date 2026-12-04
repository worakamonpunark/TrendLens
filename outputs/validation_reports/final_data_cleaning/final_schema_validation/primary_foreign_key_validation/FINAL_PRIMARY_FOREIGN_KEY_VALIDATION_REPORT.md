# Final Primary and Foreign Key Validation Report

## 1. Project Information

- Project: YouTube Trending Video Research
- Database: youtube_research
- Schema: youtube
- Stage: Step 8.6.5
- Generated: 2026-11-29T10:26:30
- Validation method: Python and temporary SQLite audit
- Status: COMPLETE — SUBSEQUENT VALIDATION REQUIRED

## 2. Executive Summary

All nine primary key constraints and sixteen foreign key
constraints were validated against the revised target schema.

A total of [computed]
target records were covered.

No duplicate primary keys, NULL primary keys, or orphan
foreign key references were detected.

| Metric | Value |
| --- | --- |
| Target Tables | 9 |
| Primary Key Constraints | 9 |
| Foreign Key Constraints | 16 |
| Single-column Primary Keys | 3 |
| Composite Primary Keys | 6 |
| Records Validated | 4932237 |
| Distinct Primary Keys | 4932237 |
| NULL Primary Key Records | 0 |
| Blank Primary Key Records | 0 |
| Duplicate Excess Records | 0 |
| Expected Foreign Key References | 5127245 |
| Validated Foreign Key References | 5127245 |
| Matched Foreign Key References | 5127245 |
| NULL Foreign Key References | 0 |
| Blank Foreign Key References | 0 |
| Orphan Foreign Key References | 0 |
| Required Foreign Key NULL Violations | 0 |
| Passed Primary Key Constraints | 9 |
| Passed Foreign Key Constraints | 16 |

## 3. Primary Key Validation

| Target Table | Primary Key | Expected Records | Actual Records | NULL Key Records | Blank Key Records | Invalid Key Records | Distinct Valid Keys | Duplicate Involved Records | Duplicate Excess Records | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| categories | category_id | 32 | 32 | 0 | 0 | 0 | 32 | 0 | 0 | PASS |
| channels | channel_id | 11071 | 11071 | 0 | 0 | 0 | 11071 | 0 | 0 | PASS |
| videos | video_id | 22829 | 22829 | 0 | 0 | 0 | 22829 | 0 | 0 | PASS |
| channel_snapshots | channel_id, extraction_date, source | 11144 | 11144 | 0 | 0 | 0 | 11144 | 0 | 0 | PASS |
| trending_snapshots | video_id, extraction_date, region | 63187 | 63187 | 0 | 0 | 0 | 63187 | 0 | 0 | PASS |
| control_snapshots | video_id, extraction_date | 3182 | 3182 | 0 | 0 | 0 | 3182 | 0 | 0 | PASS |
| comments | comment_id, source, extraction_date | 4772618 | 4772618 | 0 | 0 | 0 | 4772618 | 0 | 0 | PASS |
| comment_states | video_id, extraction_date | 35538 | 35538 | 0 | 0 | 0 | 35538 | 0 | 0 | PASS |
| control_matches | listed_video_id, control_video_id | 12636 | 12636 | 0 | 0 | 0 | 12636 | 0 | 0 | PASS |

The comments table uses the revised composite primary key:

(comment_id, source, extraction_date)

All [computed] comment observations have
distinct composite primary keys.

## 4. Foreign Key Validation

| Foreign Key ID | Child Table | Foreign Key | Parent Table | Referenced Key | Total References | NULL References | Blank References | Matched References | Orphan References | Required NULL Violations | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FK-01 | channel_snapshots | channel_id | channels | channel_id | 11144 | 0 | 0 | 11144 | 0 | 0 | PASS |
| FK-02 | comment_states | video_id | videos | video_id | 35538 | 0 | 0 | 35538 | 0 | 0 | PASS |
| FK-03 | comments | video_id | videos | video_id | 4772618 | 0 | 0 | 4772618 | 0 | 0 | PASS |
| FK-04 | control_matches | control_channel_id | channels | channel_id | 12636 | 0 | 0 | 12636 | 0 | 0 | PASS |
| FK-05 | control_matches | control_video_id | videos | video_id | 12636 | 0 | 0 | 12636 | 0 | 0 | PASS |
| FK-06 | control_matches | listed_category_id | categories | category_id | 12636 | 0 | 0 | 12636 | 0 | 0 | PASS |
| FK-07 | control_matches | listed_channel_id | channels | channel_id | 12636 | 0 | 0 | 12636 | 0 | 0 | PASS |
| FK-08 | control_matches | listed_video_id | videos | video_id | 12636 | 0 | 0 | 12636 | 0 | 0 | PASS |
| FK-09 | control_snapshots | observed_channel_id | channels | channel_id | 3182 | 0 | 0 | 3182 | 0 | 0 | PASS |
| FK-10 | control_snapshots | video_id | videos | video_id | 3182 | 0 | 0 | 3182 | 0 | 0 | PASS |
| FK-11 | trending_snapshots | observed_channel_id | channels | channel_id | 63187 | 0 | 0 | 63187 | 0 | 0 | PASS |
| FK-12 | trending_snapshots | video_id | videos | video_id | 63187 | 0 | 0 | 63187 | 0 | 0 | PASS |
| FK-13 | videos | category_id | categories | category_id | 22829 | 0 | 0 | 22829 | 0 | 0 | PASS |
| FK-14 | videos | channel_id | channels | channel_id | 22829 | 0 | 0 | 22829 | 0 | 0 | PASS |
| FK-15 | trending_snapshots | observed_category_id | categories | category_id | 63187 | 0 | 0 | 63187 | 0 | 0 | PASS |
| FK-16 | control_snapshots | observed_category_id | categories | category_id | 3182 | 0 | 0 | 3182 | 0 | 0 | PASS |

All expected foreign key references were covered and matched
against the corresponding parent key sets.

## 5. Parent Key Inventory

| Parent Table | Referenced Key | Parent Records | Distinct Parent Keys | NULL Parent Keys | Validation Status |
| --- | --- | --- | --- | --- | --- |
| channels | channel_id | 11071 | 11071 | 0 | PASS |
| videos | video_id | 22829 | 22829 | 0 | PASS |
| categories | category_id | 32 | 32 | 0 | PASS |

## 6. Comments Validation Methodology

The comments table was processed in chunks of 100,000
records.

A temporary SQLite table was used to detect duplicate
primary keys across the complete comments dataset.

Foreign key references were validated against the complete
videos primary key set.

- Chunks processed: 48
- Comment records: [computed]
- Distinct composite keys: [computed]
- Duplicate groups: 0
- Orphan references: 0
- Validation time: 149.25 seconds

The temporary SQLite database was removed after validation.

## 7. Findings and Limitations

| Finding ID | Severity | Finding | Status |
| --- | --- | --- | --- |
| KEY-01 | INFO | All nine primary key definitions were validated. | COMPLETE |
| KEY-02 | INFO | All sixteen foreign key definitions were validated. | COMPLETE |
| KEY-03 | INFO | The revised comments composite key preserves all observations. | COMPLETE |
| KEY-04 | INFO | Comment key uniqueness was checked globally across chunks. | COMPLETE |
| KEY-05 | LIMITATION | Key validation does not establish business rule compliance. | PENDING STEP 8.6.6 |
| KEY-06 | LIMITATION | Key validation was performed outside PostgreSQL. | PENDING STEP 8.6.8 |
| KEY-07 | WARNING | The revised physical database schema is not yet deployed. | PENDING STEP 8.6.7 |
| KEY-08 | WARNING | The 159 comment temporal exceptions remain unresolved. | PENDING POLICY RESOLUTION |

## 8. Final Verification

| Check ID | Verification Check | Verification Status |
| --- | --- | --- |
| CKV-01 | Key validation setup passed | PASS |
| CKV-02 | All structured primary keys passed | PASS |
| CKV-03 | All structured foreign keys passed | PASS |
| CKV-04 | Comments key validation passed | PASS |
| CKV-05 | Nine primary key constraints represented | PASS |
| CKV-06 | Sixteen foreign key constraints represented | PASS |
| CKV-07 | No duplicate primary key report definitions | PASS |
| CKV-08 | No duplicate foreign key report definitions | PASS |
| CKV-09 | All target tables represented | PASS |
| CKV-10 | All foreign key definitions match | PASS |
| CKV-11 | All expected records validated | PASS |
| CKV-12 | All primary keys distinct | PASS |
| CKV-13 | No primary key NULL violations | PASS |
| CKV-14 | No blank primary key values | PASS |
| CKV-15 | No duplicate primary keys | PASS |
| CKV-16 | All expected foreign key references validated | PASS |
| CKV-17 | All foreign key references matched | PASS |
| CKV-18 | No orphan foreign key references | PASS |
| CKV-19 | No required foreign key NULL violations | PASS |
| CKV-20 | All primary key coverage checks passed | PASS |
| CKV-21 | All foreign key coverage checks passed | PASS |
| CKV-22 | All comments chunks passed | PASS |
| CKV-23 | Comments global key counts reconcile | PASS |
| CKV-24 | All key validation error reports empty | PASS |
| CKV-25 | All primary key and foreign key constraints passed | PASS |

## 9. Conclusion

The final transformed datasets passed primary key
uniqueness, primary key completeness, and foreign key
referential integrity validation.

These results establish pre-loading key integrity under
the defined validation rules.

They do not establish full PostgreSQL loading readiness.

The next stage is Step 8.6.6 — Final Constraint and
Business Rule Validation.

No transformed source records were modified.

No PostgreSQL schema migration or data loading was performed.
