```mermaid
erDiagram
    categories {
        INTEGER category_id PK
        TEXT category_name
    }

    channels {
        TEXT channel_id PK
        TEXT channel_url
        TEXT channel_title
        TEXT custom_url
        TIMESTAMPTZ channel_created_at_utc
        TEXT country
    }

    videos {
        TEXT video_id PK
        TEXT title
        TEXT description
        TEXT tags
        TEXT video_url
        TEXT channel_id FK
        INTEGER category_id FK
        TIMESTAMPTZ published_at_utc
        TEXT language
        INTEGER duration_sec
        TEXT definition
        BOOLEAN has_caption
        TEXT live_broadcast
        BOOLEAN made_for_kids
        BOOLEAN paid_placement
    }

    channel_snapshots {
        TEXT channel_id PK, FK
        DATE extraction_date PK
        TEXT source PK
        BIGINT subscriber_count
        BIGINT channel_view_count
        BIGINT channel_video_count
        BOOLEAN subscribers_hidden
    }

    trending_snapshots {
        TEXT video_id PK, FK
        DATE extraction_date PK
        TEXT region PK
        TIMESTAMPTZ extraction_ts_utc
        TEXT observed_channel_id FK
        TIMESTAMPTZ observed_published_at_utc
        INTEGER rank
        BIGINT view_count
        BIGINT like_count
        BIGINT comment_count
        DOUBLE_PRECISION age_days
        DOUBLE_PRECISION views_per_day
        DOUBLE_PRECISION engagement_rate
        DOUBLE_PRECISION like_ratio
        BIGINT daily_view_gain
        INTEGER rank_change
        BOOLEAN is_new_entrant
        INTEGER observed_category_id FK
    }

    control_snapshots {
        TEXT video_id PK, FK
        DATE extraction_date PK
        TIMESTAMPTZ extraction_ts_utc
        TEXT observed_channel_id FK
        TIMESTAMPTZ observed_published_at_utc
        BIGINT view_count
        BIGINT like_count
        BIGINT comment_count
        DOUBLE_PRECISION age_days
        DOUBLE_PRECISION views_per_day
        DOUBLE_PRECISION engagement_rate
        DOUBLE_PRECISION like_ratio
        BIGINT daily_view_gain
        INTEGER observed_category_id FK
    }

    comments {
        TEXT comment_id PK
        TEXT video_id FK
        DATE extraction_date PK
        TEXT region
        TEXT source PK
        INTEGER comment_rank
        TEXT text
        BIGINT like_count
        BIGINT reply_count
        TIMESTAMPTZ published_at_utc
        TEXT comment_language
        BOOLEAN is_english
        DOUBLE_PRECISION sentiment_compound
        TEXT sentiment_label
    }

    comment_states {
        TEXT video_id PK, FK
        DATE extraction_date PK
        TIMESTAMPTZ last_pull_utc
        BIGINT last_comment_count
        TEXT status
    }

    control_matches {
        TEXT listed_video_id PK, FK
        TEXT control_video_id PK, FK
        DATE matched_date
        TIMESTAMPTZ matched_at_utc
        DATE source_data_date
        DATE source_channel_data_date
        INTEGER listed_category_id FK
        TIMESTAMPTZ listed_published_at_utc
        TEXT listed_channel_id FK
        BIGINT listed_subscriber_count
        TIMESTAMPTZ control_published_at_utc
        TEXT control_channel_id FK
        BIGINT control_subscriber_count
        TIMESTAMP control_channel_data_ts
        DOUBLE_PRECISION publication_gap_days
        DOUBLE_PRECISION subscriber_ratio
        INTEGER window_days
        TEXT search_region
        TEXT search_order
        INTEGER candidate_pool_size
    }

    channels ||--o{ channel_snapshots : channel_id
    videos ||--o{ comment_states : video_id
    videos ||..o{ comments : video_id
    channels ||..o{ control_matches : control_channel_id
    videos ||--o{ control_matches : control_video_id
    categories ||..o{ control_matches : listed_category_id
    channels ||..o{ control_matches : listed_channel_id
    videos ||--o{ control_matches : listed_video_id
    channels ||..o{ control_snapshots : observed_channel_id
    videos ||--o{ control_snapshots : video_id
    channels ||..o{ trending_snapshots : observed_channel_id
    videos ||--o{ trending_snapshots : video_id
    categories ||..o{ videos : category_id
    channels ||..o{ videos : channel_id
    categories ||..o{ trending_snapshots : observed_category_id
    categories ||..o{ control_snapshots : observed_category_id
```
