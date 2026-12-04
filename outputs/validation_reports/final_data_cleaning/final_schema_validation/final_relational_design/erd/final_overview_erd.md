```mermaid
erDiagram
    categories {
        INTEGER category_id PK
    }

    channels {
        TEXT channel_id PK
    }

    videos {
        TEXT video_id PK
        TEXT channel_id FK
        INTEGER category_id FK
    }

    channel_snapshots {
        TEXT channel_id PK, FK
        DATE extraction_date PK
        TEXT source PK
    }

    trending_snapshots {
        TEXT video_id PK, FK
        DATE extraction_date PK
        TEXT region PK
        TEXT observed_channel_id FK
        INTEGER observed_category_id FK
    }

    control_snapshots {
        TEXT video_id PK, FK
        DATE extraction_date PK
        TEXT observed_channel_id FK
        INTEGER observed_category_id FK
    }

    comments {
        TEXT comment_id PK
        TEXT video_id FK
        DATE extraction_date PK
        TEXT source PK
    }

    comment_states {
        TEXT video_id PK, FK
        DATE extraction_date PK
    }

    control_matches {
        TEXT listed_video_id PK, FK
        TEXT control_video_id PK, FK
        INTEGER listed_category_id FK
        TEXT listed_channel_id FK
        TEXT control_channel_id FK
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
