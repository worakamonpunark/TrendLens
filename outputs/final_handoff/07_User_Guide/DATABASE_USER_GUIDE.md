# Database User Guide

## 1. Research Database

The database integrates YouTube trending observations, control video observations, channel metadata, comments and matched video relationships.

All nine research tables are located in the youtube schema.

## 2. Database Architecture

- Reference table: categories.

- Entity tables: channels and videos.

- Observation tables: channel_snapshots, trending_snapshots and control_snapshots.

- Comment tables: comments and comment_states.

- Matching table: control_matches.

Refer to the final ERD and schema definitions in 02_Database_Design.

## 3. Table-Level Documentation

### categories

- Records: 32

- Columns: 2

- Primary key: category_id

- Description: YouTube category reference information.

- Data grain: One record per category.

- Analytical use: Category classification and grouping.

### channels

- Records: 11,071

- Columns: 6

- Primary key: channel_id

- Description: Canonical channel metadata.

- Data grain: One record per unique channel.

- Analytical use: Channel identification and characteristics.

### videos

- Records: 22,829

- Columns: 15

- Primary key: video_id

- Description: Canonical video metadata across both sources.

- Data grain: One record per unique video.

- Analytical use: Video identification and content characteristics.

### channel_snapshots

- Records: 11,144

- Columns: 7

- Primary key: channel_id, extraction_date, source

- Description: Observed channel-level statistics.

- Data grain: One record per channel, extraction date and source.

- Analytical use: Channel size and subscriber analysis.

### trending_snapshots

- Records: 63,187

- Columns: 18

- Primary key: video_id, extraction_date, region

- Description: Regional trending video observations.

- Data grain: One record per video, extraction date and region.

- Analytical use: Trending rank, engagement and regional analysis.

### control_snapshots

- Records: 3,182

- Columns: 14

- Primary key: video_id, extraction_date

- Description: Observed control video statistics.

- Data grain: One record per video and extraction date.

- Analytical use: Control video performance analysis.

### comments

- Records: 4,772,618

- Columns: 14

- Primary key: comment_id, source, extraction_date

- Description: Comment observations from trending and control sources.

- Data grain: One record per comment, source and extraction date.

- Analytical use: Comment engagement, language and sentiment analysis.

### comment_states

- Records: 35,538

- Columns: 5

- Primary key: video_id, extraction_date

- Description: Trending comment collection status.

- Data grain: One record per video and extraction date.

- Analytical use: Comment collection coverage and availability.

### control_matches

- Records: 12,636

- Columns: 20

- Primary key: listed_video_id, control_video_id

- Description: Matching relationships between listed and control videos.

- Data grain: One record per listed video and control video pair.

- Analytical use: Matched trending-control comparisons.

## 4. Python Connection Example

Install the required Python packages.

```bash
python -m pip install "psycopg[binary]" pandas
```


```python
import getpass
import psycopg
import pandas as pd

connection_config = {
    "host": "localhost",
    "port": 5432,
    "dbname": "youtube_research_local",
    "user": getpass.getuser(),
    "connect_timeout": 10
}

with psycopg.connect(**connection_config) as conn:

    conn.read_only = True

    with conn.cursor() as cur:

        cur.execute(
            "SELECT * FROM youtube.categories LIMIT 10"
        )

        rows = cur.fetchall()

        columns = [
            item.name for item in cur.description
        ]

df = pd.DataFrame(rows, columns=columns)

print(df)
```


Adjust the database name, username, host and port according to your local PostgreSQL configuration.

If password authentication is required, use a secure password prompt or local PostgreSQL authentication settings.

## 5. Analytical Access Recommendations

- Use read-only connections for exploratory analysis.

- Use schema-qualified table names.

- Avoid loading the entire comments table into memory.

- Aggregate large datasets within PostgreSQL.

- Select only required columns and observations.

- Preserve the original validated research tables.

- Create separate analytical views or tables when needed.

- Document all derived variables and aggregation decisions.

## 6. Database Performance

The database contains 27 validated B-tree indexes.

Fourteen representative queries were benchmarked using three repetitions each.

All 42 benchmark executions completed successfully.

These results reflect the local validation environment and are not production performance guarantees.
