# FINAL DATASET INVENTORY REPORT

## 1. Project Overview

Project: YouTube Trending Video Research

Stage: Step 8.1 — Final Dataset Inventory

Research Period: November 12–25, 2026

## 2. Assessment Objective

The objective of this stage is to establish a documented
baseline of the final source datasets before data quality
assessment, cleaning, transformation, and PostgreSQL loading.

## 3. Source Inventory

| Metric | Value |
|---|---:|
| Total source files | 294 |
| Primary CSV files | 22 |
| Raw JSON archive files | 272 |
| Total source size (MiB) | [computed] |
| Required primary datasets | 9 |
| Primary source records | [computed] |
| Source column definitions | 154 |

## 4. Dataset Overview

| Dataset | Records |
|---|---:|
| Categories | 32 |
| Trending Channels | [computed] |
| Trending Videos | [computed] |
| Comment States | [computed] |
| Control Channels | 889 |
| Control Videos | [computed] |
| Control Matches | [computed] |
| Trending Comments | [computed] |
| Control Comments | [computed] |
| Total | [computed] |

## 5. Trending Temporal and Regional Coverage

- The trending dataset covers every observed collection day.
- Regional coverage expanded from 8 to 24 regions.
- A total of 272 date-region combinations were observed.
- The uniform 24-region calendar contains 336 theoretical
  date-region combinations.
- The trending dataset contains [computed] unique videos.
- The intended regional expansion schedule remains unconfirmed.

## 6. Raw JSON Reconciliation

- All 272 raw JSON archive batches correspond to structured
  trending video batches.
- The raw archives contain [computed] observations.
- One excess duplicate observation was identified.
- The duplicate was excluded only from the reconciliation view.
- All [computed] reconciled video observation keys and ranks match
  the structured CSV records.
- Original raw JSON files remain unchanged.

## 7. Control Dataset Coverage

- The control cohort contains 994 unique videos.
- A total of [computed] control video observations are available.
- All four control datasets share five observed collection dates.
- Control observations have unequal temporal intervals.
- Growth metrics require further assessment using actual
  elapsed observation time.
- The intended control collection schedule remains unconfirmed.

## 8. Comment Dataset Coverage

The comment datasets contain [computed] records.

- Trending comments: [computed] records.
- Control comments: [computed] records.
- Trending video-comment date-region coverage: 91.18%.
- Trending video-level comment coverage: 93.34%.
- Control video-level comment coverage: 98.09%.
- All commented video IDs match corresponding source videos.

Videos without collected comments will be preserved.

## 9. Backfill Reconciliation

The November 23 backfill file contains:

- [computed] comment records.
- [computed] unique videos.
- 23 observed regions.

All backfill video IDs and video-region combinations match
the November 23 trending cohort.

The supported target cohort date is November 23, 2026.

The actual extraction date is November 25, 2026.

The backfill file represents 42.36% of the November 23
trending video cohort.

The original extraction date will be preserved. The backfill
does not establish complete recovery of the original collection.
The original selection criteria remain unconfirmed.

## 10. Consolidated Findings

| Severity | Findings |
|---|---:|
| INFO | 7 |
| WARNING | 2 |
| LIMITATION | 10 |
| Total | 19 |

The two warnings concern:

1. An excess duplicate observation in the raw JSON archive.
2. Unequal control video observation intervals.

Detailed findings and recommended actions are documented
in the consolidated coverage findings report.

## 11. Dataset Completeness

All nine required primary datasets are available,
readable, registered, and non-empty.

All seven inventory reconciliation checks passed.

All 16 final dataset completeness checks passed.

## 12. Coverage Verification

All 20 final overall coverage verification checks passed.

No failed checks remain in the final coverage and
completeness verification reports.

Documented warnings and collection limitations remain
applicable to subsequent research and analysis.

## 13. Data Handling Decisions

- Preserve all original source files.
- Preserve actual extraction dates.
- Retain historical observations.
- Retain videos without collected comments.
- Avoid artificially filling unobserved dates or regions.
- Use chunk-based processing for large comment datasets.
- Preserve audit records for identified source discrepancies.

## 14. Assessment Limitations

Dataset inventory completeness does not establish that
all intended observations were collected.

Record-level uniqueness, field-level missingness, data
validity, semantic consistency, and final referential
integrity require further assessment.

No original source records were modified or removed
during the inventory assessment.

## 15. Next Stage

Step 8.2 — Data Quality Assessment

The subsequent assessment will examine:

- Missing values.
- Duplicate records.
- Data types and format validity.
- Invalid and inconsistent values.
- Referential integrity.
- Cross-field and temporal consistency.
- Source-specific business rules.

## 16. Assessment Status

INVENTORY ASSESSMENT COMPLETE.

READY FOR DATA QUALITY ASSESSMENT.

Report export verification is documented separately.
