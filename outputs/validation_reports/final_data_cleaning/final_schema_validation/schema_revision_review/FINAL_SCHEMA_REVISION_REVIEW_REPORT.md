# Final Schema Revision Review Report

## 1. Executive Summary

The final schema revision review has been completed
following final data cleaning, transformation,
integration and schema comparison.

Three required schema revisions and one additional
timestamp semantics limitation were reviewed.

- Required schema revisions: 3
- Revisions recommended for implementation: 2
- Conditional revisions: 1
- Outstanding source confirmation items: 2
- Loading-blocking items: 1
- Proposed source observations removed: 0

Overall review status:

**COMPLETE WITH REQUIRED FOLLOW-UP**

## 2. SR-01 — Comment Primary Key Revision

### Previous Design

PRIMARY KEY (comment_id)

### Recommended Design

PRIMARY KEY (comment_id, source, extraction_date)

### Supporting Evidence

- Total comment observations: [computed]
- Globally distinct comment IDs: [computed]
- Excess observations under original key: [computed]
- Excess observations under revised key: 0

### Recommendation

Implement the revised composite primary key to
preserve all collected comment observations.

### Analytical Implication

Distinguish comment observations from globally
unique comments when calculating comment volumes,
engagement statistics and sentiment summaries.

### Implementation Status

PENDING

## 3. SR-02 — Comment Temporal Constraint Revision

### Previous Design

The original CHECK constraint requires the comment
publication date in Eastern Time to be earlier
than or equal to the recorded extraction date.

### Supporting Evidence

159 comment observations were published shortly
after midnight on the following calendar day.

The pattern suggests a possible cross-midnight
collection process with batch-level extraction dates.

The underlying collection semantics have not
yet been confirmed.

### Proposed Treatment

Replace the strict calendar-date CHECK constraint
with documented diagnostic validation, subject
to source confirmation or explicit approval.

Preserve all original timestamps, extraction dates
and comment observations.

### Decision Status

PENDING SOURCE CONFIRMATION

### Loading Implication

This issue must be resolved before full database
loading.

## 4. SR-03 — Historical Category Preservation

### Previous Design

Only the canonical category was stored in the
videos table.

### Recommended Design

Add observed_category_id to:

- trending_snapshots
- control_snapshots

Both fields are defined as INTEGER NOT NULL and
reference categories(category_id).

### Supporting Evidence

- Video IDs with historical category differences: 2
- Historical observations differing from canonical: 4
- Trending observations preserved: [computed]
- Control observations preserved: [computed]
- Total historical category observations: [computed]

### Recommendation

Preserve observed categories in both snapshot
tables without introducing an additional table.

### Implementation Status

PENDING

## 5. TS-01 — Control Channel Timestamp Semantics

### Affected Field

control_matches.control_channel_data_ts

### Recommended Type

TIMESTAMP WITHOUT TIME ZONE

### Supporting Evidence

- Records checked: [computed]
- Missing timestamps: 0
- Invalid timestamps: 0
- Explicit timezone indicators: 0
- Distinct timestamps: 152

### Recommendation

Retain the current timezone-naive representation
until the source timezone is confirmed.

Do not interpret this field as an absolute UTC
timestamp or calculate elapsed time against
timezone-aware timestamps without confirmation.

### Loading Implication

Non-blocking, provided the analytical limitation
is documented.

## 6. Revised Logical Database Structure

| Component | Previous | Revised |
|---|---:|---:|
| Relational Tables | 9 | 9 |
| Field Definitions | 99 | 101 |
| Primary Keys | 9 | 9 |
| Foreign Keys | 14 | 16 |
| Required Fields | 75 | 77 |
| Nullable Fields | 24 | 24 |
| Single-Column Primary Keys | 4 | 3 |
| Composite Primary Keys | 5 | 6 |
| CHECK Constraints | 46 | Pending SR-02 |
| Expected Target Records | [computed] | [computed] |

## 7. Outstanding Confirmation Requirements

### SR-02 — Comment Extraction Date

Confirm whether extraction_date represents the
collection batch date or actual retrieval date.

Alternatively, obtain explicit approval for the
proposed diagnostic validation approach.

### TS-01 — Control Channel Timestamp

Confirm the timezone associated with the original
control_channel_data_date field.

## 8. Review Verification

- Consolidated decision verification: 15/15 PASS
- Registered review reports: 26
- Proposed observations removed: 0
- Physical database changes performed: NO
- Database loading performed: NO

## 9. Next Stage

Step 8.6.3 — Final Relational Database Design & ERD

Update the relational database design, entity
relationship diagram and data dictionary to
reflect the reviewed logical schema.

The unresolved temporal constraint decision must
remain explicitly documented until resolved.