> **Historical document.** This review covers the FIRST design (notebooks 02-04). The final design is described in `docs/handoff/FINAL_RELATIONAL_DATABASE_DESIGN_REPORT.md`; several recommendations below were adopted there.

# Database design review

Review of the relational design (notebooks 02 to 04) against the **real data collected up to 2026-11-25**
(24 countries, 14 collection days, 4.37 million rows in 9 tables). The design in notebook 02 was written when only the first
days of data existed, so the point of this review is to check that it still holds on the full data and to list what to
decide before loading PostgreSQL.

## 1. Verdict

The design is sound. Every foreign key resolves, every primary key is unique after one documented clean-up of repeated
comments, and the control-matching rules hold on all 12,636 pairs. Four things needed fixing so the pipeline runs on current
data (section 3, already applied in this repository) and five design points need a team decision (section 4).

## 2. What was checked, and the result

| Check | Result |
|---|---|
| Primary key unique in all 9 tables | Pass (after removing 8,434 repeated comment rows, section 3.1) |
| 14 foreign keys, rows without a parent | **0 in every one**: videos to channels and categories; snapshots, comments and states to videos; both video ids, both channel ids and the category in `control_matches` |
| 36 domain rules (ranges, allowed values, not blank) | Pass |
| `control_matches` business rules: subscriber ratio between 0.5 and 2.0, publication gap within the 3 or 7 day window, listed and control channel differ, at most 5 controls per trending video | Pass on all 12,636 pairs (the maximum is exactly 5) |
| Every video in `control_matches.listed_video_id` is in the US, CA, GB or AU trending lists | Yes, 2,636 of the 4,044 videos in those four lists have controls |
| Cross-field rules | 10 pass, 1 documented warning (one trending row published 22 seconds after the batch timestamp; the database deliberately does not enforce it) |
| Table structure survives writing to CSV and reading back (notebook 03 round trip) | Pass for all nine tables on a subset of the comments (4 of the 14 daily files). On the full data the check passed for the first six tables; the 4.2 million row comments table needs more than 8 GB of RAM for this step, so use a 16 GB computer |
| **Load test:** all 9 validated tables copied into the PostgreSQL schema built by notebook 04, with every primary key, foreign key and CHECK constraint and all 25 indexes active | **Loaded without a single rejected row**: 4,368,459 rows in about one minute (comments: 4,229,220 rows in 52 s). The loaded database is 1.27 GB, of which the comments table with its indexes is 1.2 GB. Tested on PostgreSQL 16 with the full data to 2026-11-25 |
| Constraint enforcement tests in PostgreSQL (notebook 04: 270 tests that bad rows are rejected and good boundary rows accepted) | 270 of 270 pass, including the changed comment-date rule below (run on PostgreSQL 16 with an empty database) |

Why the shared `videos` table, the three snapshot tables and the junction table are the right shape:
* A video can be trending in one country and a control video elsewhere (8 videos are in both collections), so its role
  belongs in the snapshot and match tables, not on the video. This is the key design decision and it holds.
* `control_matches` is a true many-to-many (a control video can match several trending videos). The junction table with a
  composite key is the correct way to hold it.
* `source` inside the key of `channel_snapshots` is necessary: 67 channels appear in both collections, and some had different
  numbers on the same day.

## 3. Problems found on the full data, and what was changed

1. **Repeated `comment_id`s stopped the pipeline.** 8,434 rows repeat an id that is already present: 222 comments pulled on
   two different days by the trending collector, and 8,212 comments of the 8 videos that are in both the trending and the
   control collection. Notebook 02 stated that no ids overlap, which was true for the first days only. Notebook 03 now keeps the
   earliest `extraction_date` (trending first on a tie), which matches the design rule "keep the initial collection
   information", and saves the dropped rows to `outputs/validation_reports/removed_duplicate_comments.csv`.
   Note: 77% of the repeated comments have a different `like_count` between the two pulls. If the analysis wants the latest
   likes, change the rule to keep the latest row instead.
2. **The comment date rule rejected real rows.** The database rule "comment date on or before `extraction_date` (New York)"
   failed for 159 comments, all in the 2026-11-13 file: the run started in the evening and ran past midnight. The rule
   (notebook 03 check and the CHECK constraint in notebook 04) now allows one extra day, and the constraint tests were moved to
   the new boundary.
3. **Row counts typed into the notebooks.** Notebooks 03 and 04 compared the loaded tables with the row counts of the first design
   run (735,530 comments, 48,998 snapshots and so on), so they failed as soon as new days arrived. They now read the counts
   from the data and only fix the column counts.
4. **Cells that stopped "Run All".** A check that always raised once conflicts existed (video identity conflicts, now reported
   and handled by the policy a few cells later), four stray code snippets pasted from the extraction script, a summary cell
   placed before the table it summarises, and a PostgreSQL 18 only column. The 20 videos whose channel or publication time changed between
   days (19 reviewed by the team, 1 new: `21X2GdALul8`) are handled by the team's policy (latest metadata wins, every
   observation stays in the snapshot tables); the new one is listed in `outputs/validation_reports/unreviewed_video_conflicts.csv`.

## 4. Decisions for the team (not changed)

1. **`channel_snapshots` has no history.** There is one row per channel (10,153 rows for 10,086 channels, because 67 are in
   both collections), taken the first time the channel was seen. The proposal promises a weekly refresh of subscriber counts; the
   collector does not do it, so channel growth cannot be analysed. Either add a weekly refresh to the collector or describe the table as "channel
   profile at first sight".
2. **Counts are repeated across countries.** `trending_snapshots` has 53,739 rows for only 36,968 distinct video-days: 7,051
   video-days are listed in several countries, and the view count is identical in 96% of those. Summing views, likes or
   comments across countries double counts. Create one SQL view with a stated rule (for example, the row with the best
   rank per video and day) and build every video-level analysis on it; use the full table only for per-country questions.
3. **`comments.region` is not "the country of the comment".** For trending comments it is the first country, in the
   collector's list order, whose chart contained the video. To analyse comments by country, join `comments` to `trending_snapshots` on `video_id` (and date), or rename the
   column `first_region`.
4. **Trending and control are not comparable everywhere.** Control videos exist only for videos in the US, CA, GB and AU lists,
   while trending covers 24 countries (18,734 videos). A trending-versus-control comparison must be restricted to the 2,636 matched videos.
   Sentiment coverage also differs: 56% of trending comments have a score and 72% of control comments, so compare scored comments only
   and report the coverage.
5. **Size of the hosted database.** The loaded database is about 1.3 GB (the comments table is 800 MB as CSV, 1.2 GB in PostgreSQL with its indexes). The proposal's
   cost slide assumes a 256 MB database (the real database is over 1 GB) (Render PostgreSQL at $6 per month) and a 4-country, 100-video design. With 24 countries,
   200 videos and 4.2 million comments, the hosted PostgreSQL needs a plan of at least 2 GB (or only a comment sample or its
   aggregates go to the cloud), and the cost slide should be updated. MongoDB Atlas free (512 MB) is still enough for the aggregated summaries only.

Smaller points: add `CHECK (status IN ('ok', 'comments_disabled'))` to `comment_states` (the only two values in the data; notebook 02 left
them "to be confirmed"); the trending list holds ranks up to 200 while the proposal says 100, so decide whether to filter to the top 100
before analysis; notebook 03 reprocesses all history on every run, which is fine now and should become incremental if it is
scheduled daily.

## 5. Loading order for the next step

Load parents before children, with `COPY` from `outputs/validated_data/` (the files use `\N` for NULL):
`categories` → `channels` → `videos` → `channel_snapshots` → `trending_snapshots` → `control_snapshots` → `comments` → `comment_states` → `control_matches`.
For the 4.2 million comments, create the indexes after the load (or drop and re-create them) and run `ANALYZE` at the end.
