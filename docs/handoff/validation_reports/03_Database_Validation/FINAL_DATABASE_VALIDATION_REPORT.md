# Final Database Validation Report

## YouTube Trending and Control Video Research Database

**Database:** youtube_research

**Schema:** youtube

**Generated at (UTC):** 2026-11-26T23:38:35.551500+00:00

**Final Status:** COMPLETE WITH DOCUMENTED WARNINGS

---

## 1. Executive Summary

The PostgreSQL research database has completed all
seven database validation stages.

The final database contains 9
relational tables, 101 physical
columns, and 4,376,893 research records.

All 147 database constraints are
validated and enforced. All 27
physical indexes are valid, ready, and live.

Full bidirectional source-to-database reconciliation
confirmed that 4,376,893
records and 61,167,632 field
values are consistent with the final transformed
CSV datasets under PostgreSQL typed-value equality.

No duplicate primary key groups, orphan foreign key
references, CHECK constraint violations, or violations
of the eight evaluated business rules were identified.

The database is ready for downstream analytical work,
subject to the documented exceptions and limitations.

| Metric | Value |
| --- | --- |
| Database | youtube_research |
| Schema | youtube |
| Validation Status | COMPLETE WITH DOCUMENTED WARNINGS |
| Completed Validation Stages | 7/7 |
| Physical Tables | 9 |
| Physical Columns | 101 |
| Research Records | 4376893 |
| Total Constraints | 147 |
| Physical Indexes | 27 |
| Duplicate Primary Key Groups | 0 |
| Orphan Foreign Key References | 0 |
| CHECK Constraint Violations | 0 |
| Business Rule Violations | 0 |
| Fully Reconciled Records | 4376893 |
| Field Values Covered | 61167632 |
| Source-only Records | 0 |
| Database-only Records | 0 |
| Successful Benchmark Executions | 42/42 |
| Documented Temporal Exceptions | 160 |
| Total Verification Checks | 97 |
| Passed Verification Checks | 97 |
| Failed Verification Checks | 0 |
| Prior Validation Evidence Files | 56 |
| Ready for Downstream Analysis | YES — WITH LIMITATIONS |

## 2. Database Architecture

| Metric | Value |
| --- | --- |
| Database | youtube_research |
| Schema | youtube |
| PostgreSQL Version | 18.6 (Postgres.app) |
| Encoding | UTF8 |
| Database Time Zone | America/New_York |
| Physical Tables | 9 |
| Physical Columns | 101 |
| Research Records | 4376893 |
| NULL Values | 6252720 |
| Primary Keys | 9 |
| Foreign Keys | 16 |
| NOT NULL Constraints | 77 |
| CHECK Constraints | 45 |
| Total Constraints | 147 |
| Validated and Enforced Constraints | 147 |
| Physical Indexes | 27 |
| Primary Indexes | 9 |
| Secondary Indexes | 18 |
| Active Indexes | 27 |
| Database Size (MiB) | 1315.37 |
| Index Storage (MiB) | 391.1 |

## 3. Validation Milestones

| Step | Stage | Verification Checks | Passed Checks | Failed Checks | Status |
| --- | --- | --- | --- | --- | --- |
| 9.1 | Record Count Validation | 9 | 9 | 0 | COMPLETE |
| 9.2 | Primary and Foreign Key Validation | 9 | 9 | 0 | COMPLETE |
| 9.3 | Data Consistency Validation | 12 | 12 | 0 | COMPLETE |
| 9.4 | Business Rule Validation | 12 | 12 | 0 | COMPLETE |
| 9.5 | Source-to-Database Reconciliation | 13 | 13 | 0 | COMPLETE |
| 9.6 | Query and Index Performance | 12 | 12 | 0 | COMPLETE |
| 9.7 | Final Database Validation Report | 30 | 30 | 0 | COMPLETE |

The verification totals summarize reported checks
across validation stages. Some checks overlap and
should not be interpreted as statistically independent.

## 4. Final Table Inventory

| Target Table | Actual Records | Columns | Primary Key | Total Size (MiB) | Status |
| --- | --- | --- | --- | --- | --- |
| categories | 32 | 2 | category_id | 0.0312 | PASS |
| channels | 10086 | 6 | channel_id | 2.2422 | PASS |
| videos | 19720 | 15 | video_id | 25.8047 | PASS |
| channel_snapshots | 10153 | 7 | channel_id, extraction_date, source | 2.1094 | PASS |
| trending_snapshots | 53739 | 18 | video_id, extraction_date, region | 15.3359 | PASS |
| control_snapshots | 3182 | 14 | video_id, extraction_date | 0.9141 | PASS |
| comments | 4237654 | 14 | comment_id, source, extraction_date | 1252.6328 | PASS |
| comment_states | 29691 | 5 | video_id, extraction_date | 3.4688 | PASS |
| control_matches | 12636 | 20 | listed_video_id, control_video_id | 4.4609 | PASS |

## 5. Data Integrity Validation

| Validation Area | Metric | Value | Status |
| --- | --- | --- | --- |
| Record Count Validation | Records Validated | 4376893 | PASS |
| NULL Reconciliation | NULL Values Reconciled | 6252720 | PASS |
| Primary Key Validation | Records Evaluated | 4376893 | PASS |
| Primary Key Validation | NULL Primary Keys | 0 | PASS |
| Primary Key Validation | Duplicate Primary Key Groups | 0 | PASS |
| Foreign Key Validation | Reference Checks | 4550881 | PASS |
| Foreign Key Validation | Orphan References | 0 | PASS |
| NOT NULL Validation | Required Field Evaluations | 39475187 | PASS |
| NOT NULL Validation | Required Field NULL Violations | 0 | PASS |
| CHECK Constraint Validation | Constraint Evaluations | 34669113 | PASS |
| CHECK Constraint Validation | FALSE Results | 0 | PASS |
| CHECK Constraint Validation | UNKNOWN Results | 1778232 | ACCEPTED SQL NULL SEMANTICS |
| Business Rule Validation | Rules Passing | 8 | PASS |
| Business Rule Validation | Rule Evaluations | 4351628 | PASS |
| Business Rule Validation | Rule Violations | 0 | PASS |
| Source Reconciliation | Fully Matched Records | 4376893 | PASS |
| Source Reconciliation | Field Values Covered | 61167632 | PASS |
| Source Reconciliation | Source-only Records | 0 | PASS |
| Source Reconciliation | Database-only Records | 0 | PASS |

## 6. Source-to-Database Reconciliation

All nine transformed datasets were independently
loaded into typed temporary PostgreSQL staging tables.

Bidirectional EXCEPT ALL comparisons established
complete record-level equality, including duplicate
multiplicity and SQL NULL comparison semantics.

The validation covered
61,167,632 field values.

Source-only records: 0.

Database-only records: 0.

All nine source SHA-256 hashes matched their approved
loading configuration.

The temporary validation transaction was rolled back.
No permanent research data was modified.

## 7. Query and Index Performance

| Metric | Value |
| --- | --- |
| Representative Query Patterns | 14.0 |
| Executions per Query | 3.0 |
| Total Benchmark Executions | 42.0 |
| Successful Benchmark Executions | 42.0 |
| Query Patterns Using Indexes | 11.0 |
| Indexes Observed in Execution Plans | 9.0 |
| Fastest Execution (ms) | 0.003 |
| Slowest Execution (ms) | 285.464 |
| Full Comment Aggregation Median (ms) | 172.181 |
| Total Temporary Read Blocks | 0.0 |
| Total Temporary Written Blocks | 0.0 |

### Representative Query Results

| Query ID | Query Name | Median Execution Time (ms) | Maximum Execution Time (ms) | Index Used in Any Run | Status |
| --- | --- | --- | --- | --- | --- |
| Q01 | Video Primary Key Lookup | 0.005 | 0.321 | True | PASS |
| Q02 | Channel Primary Key Lookup | 0.008 | 0.015 | True | PASS |
| Q03 | Trending Video History | 0.015 | 0.37 | True | PASS |
| Q04 | Daily Regional Trending List | 0.093 | 0.33 | True | PASS |
| Q05 | Trending Video Metadata Join | 0.479 | 19.984 | True | PASS |
| Q06 | Video Comment Retrieval | 1.898 | 2.829 | True | PASS |
| Q07 | Video Sentiment Aggregation | 1.335 | 1.37 | True | PASS |
| Q08 | Source-level Sentiment Aggregation | 172.181 | 285.464 | False | PASS |
| Q09 | Control Match Retrieval | 0.003 | 2.354 | True | PASS |
| Q10 | Matched Control Metadata Join | 0.019 | 0.443 | True | PASS |
| Q11 | Regional Daily Trending Aggregation | 5.732 | 6.74 | False | PASS |
| Q12 | Trending Category Aggregation | 32.766 | 34.337 | False | PASS |
| Q13 | Channel Snapshot History | 0.006 | 0.248 | True | PASS |
| Q14 | Trending and Control Population Summary | 3.237 | 19.056 | True | PASS |

Sequential scans were retained when selected by
the PostgreSQL query optimizer.

Indexes not observed in the representative benchmark
plans were not classified as redundant.

Performance measurements reflect the current local
database environment and existing cache conditions.

No unindexed comparison baseline or production
concurrency benchmark was performed.

## 8. Documented Exceptions

| Exception ID | Affected Table | Description | Expected Records | Actual Records | Treatment | Root Cause | Severity | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TEMP-VID-01 | trending_snapshots | Observed publication timestamp is later than the recorded extraction timestamp. | 1 | 1 | Preserve original timestamps and retain the temporal diagnostic. | Possible batch timestamp semantics; not independently confirmed. | WARNING | EXPECTED WARNING |
| TEMP-COM-01 | comments | Comment publication date in Eastern Time is later than the recorded extraction date. | 159 | 159 | Preserve original timestamps and retain the temporal diagnostic. | Possible cross-midnight collection with batch-level extraction dates; not independently confirmed. | WARNING | EXPECTED WARNING |

The 160 documented temporal
exceptions remain preserved in the database.

They are diagnostic warnings rather than violations
of the final enforced database constraints.

Their proposed explanations have not been
independently confirmed.

The final reporting stage reconfirmed exception
counts. Exact exception identities were reconciled
during the preceding loading verification stage.

## 9. Known Limitations and Analytical Guidance

| Limitation ID | Area | Description | Recommended Treatment | Status |
| --- | --- | --- | --- | --- |
| L01 | Trending Temporal Exception | One trending observation has a publication timestamp 22 seconds after its recorded extraction timestamp. | Preserve original values and review batch timestamp semantics. | DOCUMENTED WARNING |
| L02 | Comment Temporal Exceptions | 159 comments have publication dates after their recorded extraction date in Eastern Time. | Preserve original timestamps. Cross-midnight collection is a possible explanation. | DOCUMENTED WARNING |
| L03 | Control Timestamp Time Zone | The original time zone of control_channel_data_ts has not been independently confirmed. | Retain TIMESTAMP WITHOUT TIME ZONE and avoid assuming an unsupported time zone. | OPEN LIMITATION |
| L04 | Control Population Overlap | Eight videos occur in both trending and control populations. All 127 associated matches precede their first observed trending timestamp. | Use observation-based eligibility and avoid claiming that control videos never trended. | DOCUMENTED LIMITATION |
| L05 | Comment Observation Granularity | Comment observations are distinguished by comment_id, source, and extraction_date. | Use COUNT(*) for observations and COUNT(DISTINCT comment_id) for unique comments. | DOCUMENTED DESIGN DECISION |
| L06 | Regional Trending Granularity | A video can appear in multiple regions on the same extraction date. | Avoid summing repeated global video metrics across regional observations without appropriate aggregation. | ANALYTICAL GUIDANCE |
| L07 | Irregular Control Observation Intervals | Control snapshots are not observed at uniform daily intervals. | Use actual elapsed time when deriving daily growth metrics. | ANALYTICAL GUIDANCE |
| L08 | Sentiment Coverage | Sentiment scores are unavailable for a substantial proportion of comment observations. | Report scored sample sizes and missingness. Do not interpret NULL sentiment as neutral. | ANALYTICAL GUIDANCE |
| L09 | Historical Matching Criteria | Historical category eligibility and matching feature calculations were not independently reconstructed at the exact matching time. | Preserve recorded matching features and document the original collection methodology. | OPEN LIMITATION |
| L10 | Performance Generalizability | Performance benchmarks reflect the current local environment and existing cache conditions. | Do not generalize results to production concurrency or claim measured index speedup. | DOCUMENTED LIMITATION |
| L11 | Fresh Database Deployment | The final deployment scripts have not been independently executed against a fresh database. | Use the deployment guide and perform deployment verification when reproducing the database. | OPEN LIMITATION |
| L12 | Source Reconciliation Scope | Full reconciliation establishes equality between the transformed CSV files and PostgreSQL values. | Do not interpret this as independent verification of original YouTube API accuracy or completeness. | DOCUMENTED LIMITATION |
| L13 | CHECK Definition Verification | CHECK constraint names, enforcement status and implemented expressions were evaluated. Full semantic equivalence against every intended deployment expression was not independently proven. | Retain the approved deployment SQL and constraint inventory for reproducibility. | DOCUMENTED LIMITATION |
| L14 | Collection Coverage | Trending collection coverage varies by collection phase. Control observation dates are irregular. | Use observed coverage rather than assuming a complete balanced panel. | ANALYTICAL GUIDANCE |

## 10. Downstream Analytical Handoff

| Target Table | Table Purpose | Record Granularity | Downstream Application |
| --- | --- | --- | --- |
| categories | Category reference dimension | category_id | Category-based grouping and metadata joins |
| channels | Canonical channel metadata | channel_id | Channel-level descriptive analysis |
| videos | Canonical video metadata | video_id | Video-level metadata and feature construction |
| channel_snapshots | Source-specific channel observations | channel_id, extraction_date, source | Channel size and historical channel metrics |
| trending_snapshots | Regional trending video observations | video_id, extraction_date, region | Trending rank, growth and regional analysis |
| control_snapshots | Control video observations | video_id, extraction_date | Control group growth and engagement analysis |
| comments | Source-specific comment observations | comment_id, source, extraction_date | Comment activity and sentiment analysis |
| comment_states | Trending comment collection states | video_id, extraction_date | Comment collection coverage and status |
| control_matches | Listed-to-control matching relationships | listed_video_id, control_video_id | Matched comparisons and control-group analysis |

The database is ready to support:

- SQL-based analytical queries.
- Derived feature construction.
- Research-specific summary tables.
- Trending and control group comparisons.
- Statistical analysis.
- Data visualization and interpretation.

Downstream analytical transformations should
respect the documented record granularity,
historical observations, missingness, and
matching limitations.

## 11. Final Verification

| Verification | Expected | Actual | Status |
| --- | --- | --- | --- |
| Preceding Validation Stages Completed | 6 | 6 | PASS |
| Physical Tables | 9 | 9 | PASS |
| Physical Columns | 101 | 101 | PASS |
| Research Records | 4376893 | 4376893 | PASS |
| NULL Values Reconciled | 6252720 | 6252720 | PASS |
| Primary Keys | 9 | 9 | PASS |
| Foreign Keys | 16 | 16 | PASS |
| NOT NULL Constraints | 77 | 77 | PASS |
| CHECK Constraints | 45 | 45 | PASS |
| Total Constraints | 147 | 147 | PASS |
| Active Constraints | 147 | 147 | PASS |
| Physical Indexes | 27 | 27 | PASS |
| Active Indexes | 27 | 27 | PASS |
| NULL Primary Keys | 0 | 0 | PASS |
| Duplicate Primary Key Groups | 0 | 0 | PASS |
| Orphan Foreign Keys | 0 | 0 | PASS |
| Required Field NULL Violations | 0 | 0 | PASS |
| CHECK Constraint Violations | 0 | 0 | PASS |
| Fully Reconciled Records | 4376893 | 4376893 | PASS |
| Reconciled Field Values | 61167632 | 61167632 | PASS |
| Source-only Records | 0 | 0 | PASS |
| Database-only Records | 0 | 0 | PASS |
| Benchmark Query Patterns | 14 | 14 | PASS |
| Successful Benchmark Executions | 42 | 42 | PASS |
| Expected Trending Temporal Exceptions | 1 | 1 | PASS |
| Expected Comment Temporal Exceptions | 159 | 159 | PASS |
| Unexpected Temporal Count Differences | 0 | 0 | PASS |
| Final Table Record Counts | 9 | 9 | PASS |
| Verified Validation Evidence Files | 56 | 56 | PASS |
| Verified Handoff Deliverables | 14 | 14 | PASS |

## 12. Deliverable Inventory

Prior validation evidence files:
56.

The detailed evidence inventory is provided in
final_validation_evidence_inventory.csv.

| Deliverable Type | Deliverable | Relative Path | Exists | Status |
| --- | --- | --- | --- | --- |
| Validated Dataset | categories.csv | transformed_data_final/categories.csv | True | PASS |
| Validated Dataset | channels.csv | transformed_data_final/channels.csv | True | PASS |
| Validated Dataset | videos.csv | transformed_data_final/videos.csv | True | PASS |
| Validated Dataset | channel_snapshots.csv | transformed_data_final/channel_snapshots.csv | True | PASS |
| Validated Dataset | trending_snapshots.csv | transformed_data_final/trending_snapshots.csv | True | PASS |
| Validated Dataset | control_snapshots.csv | transformed_data_final/control_snapshots.csv | True | PASS |
| Validated Dataset | comments.csv | transformed_data_final/comments.csv | True | PASS |
| Validated Dataset | comment_states.csv | transformed_data_final/comment_states.csv | True | PASS |
| Validated Dataset | control_matches.csv | transformed_data_final/control_matches.csv | True | PASS |
| Database Deployment | 01_create_tables.sql | sql_scripts/final_schema/01_create_tables.sql | True | PASS |
| Database Deployment | 02_create_constraints.sql | sql_scripts/final_schema/02_create_constraints.sql | True | PASS |
| Database Deployment | 03_create_indexes.sql | sql_scripts/final_schema/03_create_indexes.sql | True | PASS |
| Database Deployment | 04_temporal_diagnostic_validation.sql | sql_scripts/final_schema/04_temporal_diagnostic_validation.sql | True | PASS |
| Database Deployment | FINAL_DATABASE_DEPLOYMENT_GUIDE.md | sql_scripts/final_schema/FINAL_DATABASE_DEPLOYMENT_GUIDE.md | True | PASS |

## 13. Final Conclusion

The relational database design, PostgreSQL
implementation, final data transformation,
full data loading, and database validation
have been completed.

The database satisfies the implemented structural
and data integrity requirements and the evaluated
research-specific business rules.

The final transformed datasets are fully reconciled
with the committed PostgreSQL research tables.

The database is ready for downstream analytical
work, with the documented warnings and limitations
retained for transparent interpretation.

**Final Status: COMPLETE WITH DOCUMENTED WARNINGS**