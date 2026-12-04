# Analytical Handoff

## 1. Completed Database Engineering Work

The database engineering workflow includes:

1. Data extraction code review.
2. Dataset loading and inventory.
3. Data exploration.
4. Relational database design.
5. Entity relationship diagram development.
6. Schema validation.
7. PostgreSQL implementation.
8. Final data cleaning, transformation and loading.
9. Database validation.
10. Database backup and restoration verification.

The research database is ready for downstream analysis,
subject to the documented limitations.

## 2. Validated Database Inventory

- Physical tables: 9
- Physical columns: 101
- Research records: 4,932,237
- Primary keys: 9
- Foreign keys: 16
- NOT NULL constraints: 77
- CHECK constraints: 45
- Total constraints: 147
- Indexes: 27
- Fully reconciled field values: 68,915,909
- Unmatched restoration records: 0

## 3. Important Analytical Considerations

### 3.1 Regional Trending Observations

Trending observations are recorded at the
video-date-region level.

A video may appear in multiple regions on the same date.

Video-level views, likes and comment counts generally
represent global YouTube statistics rather than
region-specific audience measurements.

Do not sum global metrics across repeated regional
observations without defining a deduplication policy.

Select a consistent video-date observation before
conducting global video performance analysis.

### 3.2 Trending and Control Membership

Eight unique videos appear in both source populations.

Trending and control membership is observation-dependent.

Control videos were selected using the trending information
available at the time of matching.

A control video may subsequently appear in the observed
trending dataset.

Do not assign permanent mutually exclusive source labels
using only the videos table.

Use trending_snapshots, control_snapshots and
control_matches to define analytical populations.

### 3.3 Matched Control Analysis

The control_matches table contains:

- 12,636 matching relationships.
- 2,636 unique listed videos.
- 994 unique control videos.

Each listed video has up to five matched controls.

Control videos may be reused across listed videos.

Account for unequal match counts and repeated controls
when constructing comparison samples.

Matching does not establish random assignment or
causal identification.

### 3.4 Temporal Coverage

Trending observations cover the collection period in the snapshot.

The first four collection dates contain eight regions.
The remaining ten dates contain 24 regions.

There are 320 observed date-region combinations.

The control dataset contains five observation dates
with irregular observation intervals.

Do not assume a balanced panel or equal observation
intervals.

Interpret growth metrics alongside actual elapsed time.

### 3.5 Comment Observations

The comments table contains 4,772,618 observations.

Its composite primary key consists of:

- comment_id
- source
- extraction_date

Repeated comment IDs may represent observations from
different dates or sources.

COUNT(*) measures comment observations.

COUNT(DISTINCT comment_id) measures unique comments
within the selected analytical population.

Choose the appropriate observation when comparing
comment-level engagement over time.

### 3.6 Sentiment Coverage

Observed sentiment coverage:

- Trending: approximately 56.22%.
- Control: approximately 71.55%.

Missing sentiment scores remain NULL.

Do not replace missing sentiment scores with zero.

Report sentiment coverage alongside sentiment averages.

Different coverage rates may introduce selection bias
into trending-control comparisons.

### 3.7 Comment Backfill

The comment backfill contains records
collected on a later extraction date than its target date.

Actual extraction dates were preserved.

Do not infer collection dates solely from source filenames.

### 3.8 Historical Metadata

Canonical metadata is stored in videos and channels.

Historical video snapshots preserve observed channel IDs,
publication timestamps and category IDs.

Use historical observation fields when historical
accuracy is required.

Canonical metadata does not necessarily represent the
metadata available at every historical date.

### 3.9 Documented Temporal Exceptions

There are 160 documented temporal exceptions:

- One trending publication timestamp occurs 22 seconds
  after the recorded extraction timestamp.
- 159 comment publication timestamps occur shortly after
  midnight following their recorded extraction date.

These observations were retained without arbitrary
timestamp modification.

Batch timestamp semantics and cross-midnight collection
are possible explanations, but their underlying causes
have not been independently confirmed.

These exceptions remain documented diagnostic warnings.

### 3.10 Missing Values and Metric Interpretation

Missing values were preserved where permitted by
the final database schema.

Negative daily_view_gain and rank_change values may
represent valid observed changes.

Engagement rates are not constrained to a maximum of 1.

The timezone of control_channel_data_ts remains
unconfirmed.

## 4. Recommended Downstream Analytical Workflow

1. Define the research question and analytical unit.
2. Select relevant observation tables.
3. Establish consistent temporal coverage.
4. Construct derived analytical features.
5. Define trending and control populations.
6. Apply appropriate matched comparison rules.
7. Assess missingness and sample coverage.
8. Create analytical summary tables or views.
9. Develop visualizations and interpret results.
10. Document analytical assumptions and limitations.

## 5. Recommended Analytical Topics

- Regional trending patterns.
- Video category composition.
- Trending rank persistence.
- Video engagement and growth.
- Channel-level characteristics.
- Matched trending-control comparisons.
- Comment engagement and sentiment.
- Cross-region content visibility.

These are suggested analytical directions rather than
completed research findings.

## 6. Handoff Status

Database engineering: COMPLETE WITH DOCUMENTED WARNINGS.

Database restoration: VERIFIED.

Downstream analytical development: READY TO BEGIN.

Final research conclusions, analytical feature selection
and visualization decisions remain downstream tasks.
