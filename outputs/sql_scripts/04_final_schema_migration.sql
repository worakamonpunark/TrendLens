-- Final PostgreSQL schema migration
-- Approved revisions: SR-01, SR-02, SR-03
-- Intended for the original empty project schema

BEGIN;

SET LOCAL lock_timeout = '10s';
SET LOCAL statement_timeout = '120s';

LOCK TABLE youtube."categories", youtube."channels", youtube."videos", youtube."channel_snapshots", youtube."trending_snapshots", youtube."control_snapshots", youtube."comments", youtube."comment_states", youtube."control_matches" IN ACCESS EXCLUSIVE MODE;


DO $$
DECLARE
    target_table TEXT;
    row_count BIGINT;
BEGIN
    FOREACH target_table IN ARRAY ARRAY[
        'categories',
        'channels',
        'videos',
        'channel_snapshots',
        'trending_snapshots',
        'control_snapshots',
        'comments',
        'comment_states',
        'control_matches'
    ]
    LOOP
        EXECUTE format(
            'SELECT COUNT(*) FROM youtube.%I',
            target_table
        )
        INTO row_count;

        IF row_count <> 0 THEN
            RAISE EXCEPTION
                'Migration blocked: table % is not empty',
                target_table;
        END IF;
    END LOOP;
END $$;


ALTER TABLE "youtube".comments DROP CONSTRAINT "pk_comments";

ALTER TABLE "youtube".comments
            ADD CONSTRAINT "pk_comments"
            PRIMARY KEY (
                comment_id,
                source,
                extraction_date
            );

ALTER TABLE "youtube".comments DROP CONSTRAINT "ck_comments_publication_before_collection";

ALTER TABLE "youtube"."trending_snapshots"
                ADD COLUMN observed_category_id
                INTEGER NOT NULL;

ALTER TABLE "youtube"."trending_snapshots"
                ADD CONSTRAINT "fk_trending_snapshots_observed_category_id"
                FOREIGN KEY (observed_category_id)
                REFERENCES "youtube".categories (category_id);

CREATE INDEX "idx_trending_snapshots_observed_category_id"
                ON "youtube"."trending_snapshots" (observed_category_id);

ALTER TABLE "youtube"."control_snapshots"
                ADD COLUMN observed_category_id
                INTEGER NOT NULL;

ALTER TABLE "youtube"."control_snapshots"
                ADD CONSTRAINT "fk_control_snapshots_observed_category_id"
                FOREIGN KEY (observed_category_id)
                REFERENCES "youtube".categories (category_id);

CREATE INDEX "idx_control_snapshots_observed_category_id"
                ON "youtube"."control_snapshots" (observed_category_id);

COMMIT;
