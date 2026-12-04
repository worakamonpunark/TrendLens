# Final Constraint and Business Rule Validation Report

## 1. Project Information

- Project: YouTube Trending Video Research
- Database: youtube_research
- Schema: youtube
- Stage: Step 8.6.6
- Generated: 2026-11-29T10:27:10
- Status: COMPLETE WITH REQUIRED FOLLOW-UP

## 2. Executive Summary

The final transformed datasets were evaluated against
36 domain rules, 11 cross-field rules, and eight
research-specific business rules.

All mandatory rules passed.

Two diagnostic rules identified previously documented
temporal exceptions involving one trending video
observation and 159 comment observations.

All original transformed records and timestamps
were preserved.

| Metric | Value |
| --- | --- |
| Target Tables | 9 |
| Target Records | 4932237 |
| Domain Rules | 36 |
| Cross-field Rules | 11 |
| Business Rules | 8 |
| Total Validation Rules | 55 |
| Passed Rules | 53 |
| Warning Rules | 2 |
| Failed Rules | 0 |
| Total Rule Evaluations | 48790316 |
| NULL Rule Results | 2047325 |
| Mandatory Rule Violations | 0 |
| Diagnostic Exceptions | 160 |
| Video Temporal Exceptions | 1 |
| Comment Temporal Exceptions | 159 |
| Comments Chunks Processed | 48 |
| Database Loading Blockers | 1 |

## 3. Validation Category Summary

| Rule Category | Expected Rules | Validated Rules | Passed Rules | Warning Rules | Failed Rules | Rule Evaluations | NULL Rule Results | Violations | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOMAIN | 36 | 36 | 36 | 0 | 0 | 24668408 | 2047325 | 0 | PASS |
| CROSS-FIELD | 11 | 11 | 9 | 2 | 0 | 19220021 | 0 | 160 | WARNING |
| BUSINESS | 8 | 8 | 8 | 0 | 0 | 4901887 | 0 | 0 | PASS |

## 4. Table-level Validation Summary

| Target Table | Expected Records | Domain Rules | Cross-field Rules | Total Rules | Passed Rules | Warning Rules | Failed Rules | Rule Evaluations | Violations | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| categories | 32 | 2 | 0 | 2 | 2 | 0 | 0 | 64 | 0 | PASS |
| channels | 11071 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | NOT APPLICABLE |
| videos | 22829 | 1 | 0 | 1 | 1 | 0 | 0 | 22829 | 0 | PASS |
| channel_snapshots | 11144 | 4 | 0 | 4 | 4 | 0 | 0 | 44576 | 0 | PASS |
| trending_snapshots | 63187 | 9 | 1 | 10 | 9 | 1 | 0 | 631870 | 1 | WARNING |
| control_snapshots | 3182 | 7 | 1 | 8 | 8 | 0 | 0 | 25456 | 0 | PASS |
| comments | 4772618 | 5 | 4 | 9 | 8 | 1 | 0 | 42953562 | 159 | WARNING |
| comment_states | 35538 | 2 | 0 | 2 | 2 | 0 | 0 | 71076 | 0 | PASS |
| control_matches | 12636 | 6 | 5 | 11 | 11 | 0 | 0 | 138996 | 0 | PASS |

## 5. Domain Constraint Validation

| Rule ID | Target Table | Rule Category | Rule Description | Severity | Records Evaluated | NULL Rule Results | Valid Records | Violations | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DM-01 | categories | DOMAIN | category_id > 0 | ERROR | 32 | 0 | 32 | 0 | PASS |
| DM-02 | categories | DOMAIN | category_name is not blank | ERROR | 32 | 0 | 32 | 0 | PASS |
| DM-03 | videos | DOMAIN | duration_sec >= 0 | ERROR | 22829 | 0 | 22829 | 0 | PASS |
| DM-04 | channel_snapshots | DOMAIN | source belongs to trending or control | ERROR | 11144 | 0 | 11144 | 0 | PASS |
| DM-05 | channel_snapshots | DOMAIN | subscriber_count >= 0 | ERROR | 11144 | 0 | 11144 | 0 | PASS |
| DM-06 | channel_snapshots | DOMAIN | channel_view_count >= 0 | ERROR | 11144 | 0 | 11144 | 0 | PASS |
| DM-07 | channel_snapshots | DOMAIN | channel_video_count >= 0 | ERROR | 11144 | 0 | 11144 | 0 | PASS |
| DM-08 | trending_snapshots | DOMAIN | region is not blank | ERROR | 63187 | 0 | 63187 | 0 | PASS |
| DM-09 | trending_snapshots | DOMAIN | rank >= 1 | ERROR | 63187 | 0 | 63187 | 0 | PASS |
| DM-10 | trending_snapshots | DOMAIN | view_count >= 0 | ERROR | 63187 | 0 | 63187 | 0 | PASS |
| DM-11 | trending_snapshots | DOMAIN | like_count >= 0 | ERROR | 63187 | 455 | 62732 | 0 | PASS |
| DM-12 | trending_snapshots | DOMAIN | comment_count >= 0 | ERROR | 63187 | 167 | 63020 | 0 | PASS |
| DM-13 | trending_snapshots | DOMAIN | age_days is finite and >= 0 | ERROR | 63187 | 0 | 63187 | 0 | PASS |
| DM-14 | trending_snapshots | DOMAIN | views_per_day is finite and >= 0 | ERROR | 63187 | 0 | 63187 | 0 | PASS |
| DM-15 | trending_snapshots | DOMAIN | engagement_rate is finite and >= 0 | ERROR | 63187 | 611 | 62576 | 0 | PASS |
| DM-16 | trending_snapshots | DOMAIN | like_ratio is finite and >= 0 | ERROR | 63187 | 455 | 62732 | 0 | PASS |
| DM-17 | control_snapshots | DOMAIN | view_count >= 0 | ERROR | 3182 | 0 | 3182 | 0 | PASS |
| DM-18 | control_snapshots | DOMAIN | like_count >= 0 | ERROR | 3182 | 13 | 3169 | 0 | PASS |
| DM-19 | control_snapshots | DOMAIN | comment_count >= 0 | ERROR | 3182 | 12 | 3170 | 0 | PASS |
| DM-20 | control_snapshots | DOMAIN | age_days is finite and >= 0 | ERROR | 3182 | 0 | 3182 | 0 | PASS |
| DM-21 | control_snapshots | DOMAIN | views_per_day is finite and >= 0 | ERROR | 3182 | 0 | 3182 | 0 | PASS |
| DM-22 | control_snapshots | DOMAIN | engagement_rate is finite and >= 0 | ERROR | 3182 | 25 | 3157 | 0 | PASS |
| DM-23 | control_snapshots | DOMAIN | like_ratio is finite and >= 0 | ERROR | 3182 | 13 | 3169 | 0 | PASS |
| DM-24 | comment_states | DOMAIN | last_comment_count >= 0 | ERROR | 35538 | 95 | 35443 | 0 | PASS |
| DM-25 | comment_states | DOMAIN | status is not blank | ERROR | 35538 | 0 | 35538 | 0 | PASS |
| DM-26 | control_matches | DOMAIN | listed_subscriber_count > 0 | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| DM-27 | control_matches | DOMAIN | control_subscriber_count > 0 | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| DM-28 | control_matches | DOMAIN | publication_gap_days is finite and >= 0 | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| DM-29 | control_matches | DOMAIN | subscriber_ratio between 0.5 and 2 | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| DM-30 | control_matches | DOMAIN | window_days belongs to 3 or 7 | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| DM-31 | control_matches | DOMAIN | candidate_pool_size >= 1 | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| DM-32 | comments | DOMAIN | source belongs to trending or control | ERROR | 4772618 | 0 | 4772618 | 0 | PASS |
| DM-33 | comments | DOMAIN | comment_rank >= 1 | ERROR | 4772618 | 0 | 4772618 | 0 | PASS |
| DM-34 | comments | DOMAIN | like_count >= 0 | ERROR | 4772618 | 0 | 4772618 | 0 | PASS |
| DM-35 | comments | DOMAIN | reply_count >= 0 | ERROR | 4772618 | 0 | 4772618 | 0 | PASS |
| DM-36 | comments | DOMAIN | sentiment_compound between -1 and 1 | ERROR | 4772618 | 2045479 | 2727139 | 0 | PASS |

## 6. Cross-field Constraint Validation

| Rule ID | Target Table | Rule Category | Rule Description | Severity | Records Evaluated | NULL Rule Results | Valid Records | Violations | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CF-01 | trending_snapshots | CROSS-FIELD | observed_published_at_utc <= extraction_ts_utc | DIAGNOSTIC | 63187 | 0 | 63186 | 1 | WARNING |
| CF-02 | control_snapshots | CROSS-FIELD | observed_published_at_utc <= extraction_ts_utc | ERROR | 3182 | 0 | 3182 | 0 | PASS |
| CF-03 | control_matches | CROSS-FIELD | listed_video_id differs from control_video_id | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| CF-04 | control_matches | CROSS-FIELD | listed_channel_id differs from control_channel_id | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| CF-05 | control_matches | CROSS-FIELD | publication_gap_days <= window_days | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| CF-06 | control_matches | CROSS-FIELD | listed_published_at_utc <= matched_at_utc | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| CF-07 | control_matches | CROSS-FIELD | control_published_at_utc <= matched_at_utc | ERROR | 12636 | 0 | 12636 | 0 | PASS |
| CF-08 | comments | CROSS-FIELD | Publication date in Eastern Time <= extraction_date | DIAGNOSTIC | 4772618 | 0 | 4772459 | 159 | WARNING |
| CF-09 | comments | CROSS-FIELD | Sentiment score and label have consistent NULL status | ERROR | 4772618 | 0 | 4772618 | 0 | PASS |
| CF-10 | comments | CROSS-FIELD | Trending comments require a nonblank region | ERROR | 4772618 | 0 | 4772618 | 0 | PASS |
| CF-11 | comments | CROSS-FIELD | Control comments require NULL region | ERROR | 4772618 | 0 | 4772618 | 0 | PASS |

## 7. Business Rule Validation

| Rule ID | Rule Category | Rule Description | Evaluation Unit | Records Evaluated | Valid Records | Violations | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BR-01 | BUSINESS | Each listed video has at most five control videos | Listed video groups | 2636 | 2636 | 0 | PASS |
| BR-02 | BUSINESS | Matched control videos use distinct control channels | Listed video groups | 2636 | 2636 | 0 | PASS |
| BR-03 | BUSINESS | Listed videos exist in trending snapshots | Match records | 12636 | 12636 | 0 | PASS |
| BR-04 | BUSINESS | Matched control videos exist in control snapshots | Match records | 12636 | 12636 | 0 | PASS |
| BR-05 | BUSINESS | Trending comments reference trending videos | Trending comment observations | 4261190 | 4261190 | 0 | PASS |
| BR-06 | BUSINESS | Control comments reference control videos | Control comment observations | 511428 | 511428 | 0 | PASS |
| BR-07 | BUSINESS | Comment states reference trending videos | Comment state records | 35538 | 35538 | 0 | PASS |
| BR-08 | BUSINESS | Trending ranks do not exceed 200 | Trending snapshot records | 63187 | 63187 | 0 | PASS |

## 8. Control Matching Summary

| Metric | Value |
| --- | --- |
| Total Match Records | 12636.0 |
| Distinct Matched Listed Videos | 2636.0 |
| Distinct Matched Control Videos | 994.0 |
| Average Controls per Listed Video | 4.7936 |
| Minimum Controls per Listed Video | 1.0 |
| Maximum Controls per Listed Video | 5.0 |
| Listed Videos with Five Controls | 2397.0 |
| Listed Videos with Repeated Control Channels | 0.0 |
| Trending and Control Video Role Overlap | 8.0 |

| Control Videos per Listed Video | Listed Video Count | Listed Video Share (%) |
| --- | --- | --- |
| 1 | 40 | 1.5175 |
| 2 | 54 | 2.0486 |
| 3 | 77 | 2.9211 |
| 4 | 68 | 2.5797 |
| 5 | 2397 | 90.9332 |

## 9. Temporal Exception Review

| Exception ID | Target Table | Expected Exceptions | Actual Exceptions | Pattern Reconciled | Identity Reconciliation | Proposed Treatment | Root Cause Confirmed | Policy Status | Blocks Database Loading | Validation Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TEMP-VID-01 | trending_snapshots | 1 | 1 | True | PASS | Retain original timestamps and diagnostic warning | False | DOCUMENTED WARNING | False | WARNING |
| TEMP-COM-01 | comments | 159 | 159 | True | PASS | Preserve records and replace strict temporal CHECK with diagnostic validation, subject to approval | False | PENDING POLICY APPROVAL | True | WARNING |

### Comment Temporal Exception Profile

| Metric | Value |
| --- | --- |
| Affected Records | 159 |
| Distinct Comments | 159 |
| Distinct Videos | 45 |
| Distinct Regions | 5 |
| Earliest Published At ET | 2026-11-14 00:00:00-05:00 |
| Latest Published At ET | 2026-11-14 00:12:03-05:00 |
| Minimum Minutes After Midnight | 0.0 |
| Maximum Minutes After Midnight | 12.05 |
| Previously Documented Pattern Reconciled | True |
| Exact Identity Reconciliation | PASS |

The observed temporal pattern is consistent with
possible collection across midnight.

However, actual retrieval timestamps and the precise
source extraction-date semantics have not been
independently confirmed.

The strict comments temporal CHECK constraint remains
a loading blocker until an appropriate policy is
explicitly approved or the source semantics are confirmed.

The proposed treatment is to preserve the original
observations and evaluate temporal inconsistencies
through diagnostic validation.

No arbitrary temporal tolerance was introduced.

## 10. Findings and Limitations

| Finding ID | Severity | Finding | Status |
| --- | --- | --- | --- |
| CV-01 | INFO | All 36 domain rules passed. | COMPLETE |
| CV-02 | INFO | All eight business rules passed. | COMPLETE |
| CV-03 | INFO | No mandatory rule violations were detected. | COMPLETE |
| CV-04 | WARNING | One trending video temporal exception was retained. | DOCUMENTED |
| CV-05 | WARNING | 159 comment temporal exceptions were retained. | PENDING POLICY APPROVAL |
| CV-06 | LIMITATION | Actual comment retrieval timestamps are unavailable. | SOURCE SEMANTICS UNCONFIRMED |
| CV-07 | LIMITATION | Historical control matching eligibility was not independently reconstructed. | DOCUMENTED |
| CV-08 | LIMITATION | Business rule checks do not independently recompute every derived metric. | DOCUMENTED |
| CV-09 | LIMITATION | Validation was performed outside PostgreSQL. | PENDING STEP 8.6.8 |
| CV-10 | WARNING | The revised PostgreSQL schema has not been deployed. | PENDING STEP 8.6.7 |
| CV-11 | LIMITATION | Control channel data timestamp timezone remains unconfirmed. | DOCUMENTED |
| CV-12 | LIMITATION | Comment temporal identity reconciliation: PASS | DOCUMENTED |

## 11. Final Verification

| Check ID | Verification Check | Verification Status |
| --- | --- | --- |
| CCV-01 | Structured constraint validation completed | PASS |
| CCV-02 | Comments constraint validation completed | PASS |
| CCV-03 | Business rule validation completed | PASS |
| CCV-04 | Temporal exception review completed | PASS |
| CCV-05 | All 36 domain rules represented | PASS |
| CCV-06 | All 11 cross-field rules represented | PASS |
| CCV-07 | All eight business rules represented | PASS |
| CCV-08 | All 55 rules represented | PASS |
| CCV-09 | Rule identifiers are unique | PASS |
| CCV-10 | All 36 domain rules passed | PASS |
| CCV-11 | All eight business rules passed | PASS |
| CCV-12 | Nine cross-field rules passed | PASS |
| CCV-13 | Two diagnostic warning rules identified | PASS |
| CCV-14 | No failed rules | PASS |
| CCV-15 | No mandatory violations | PASS |
| CCV-16 | All 160 diagnostic exceptions accounted for | PASS |
| CCV-17 | All 47 row-level rules have full record coverage | PASS |
| CCV-18 | All 43 comments chunks represented | PASS |
| CCV-19 | No comments chunk has mandatory violations | PASS |
| CCV-20 | All nine tables represented in table summary | PASS |
| CCV-21 | All rule evaluation outcomes reconcile | PASS |
| CCV-22 | All diagnostic exceptions retained | PASS |
| CCV-23 | No new temporal exception pattern identified | PASS |
| CCV-24 | Comment temporal policy remains a loading blocker | PASS |
| CCV-25 | Exact identity comparison has no detected mismatch | PASS |

## 12. Completion Status

The final transformed datasets passed all mandatory
domain, cross-field, and business rule checks
implemented in this validation stage.

Documented temporal diagnostic exceptions remain.

The proposed PostgreSQL schema revisions have not
yet been deployed.

Database loading readiness is not established.

The next stage is Step 8.6.7 — PostgreSQL Schema
Migration, subject to resolution of the comments
temporal constraint policy.

No source records were modified.

No PostgreSQL schema changes were performed.

No PostgreSQL data loading was performed.
