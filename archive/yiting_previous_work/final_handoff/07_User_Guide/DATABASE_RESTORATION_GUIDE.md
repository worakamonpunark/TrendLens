# PostgreSQL Database Restoration Guide

## 1. Database Overview

- Original database: youtube_research

- Research schema: youtube

- PostgreSQL version tested: 18.6

- Backup format: PostgreSQL custom archive

- Backup size: 269.71 MiB

- Physical tables: 9

- Physical columns: 101

- Research records: 4,376,893

- Constraints: 147

- Indexes: 27

The database archive has been independently restored and fully reconciled against all nine validated datasets.

## 2. Required Software

Install PostgreSQL 18 and ensure that psql, createdb and pg_restore are available from your terminal.

PostgreSQL 18.6 was used for the original restoration test. Other versions and operating systems have not been independently tested.

## 3. Required Files

- PostgreSQL custom-format backup archive.

- SHA-256 checksum file.

- This restoration guide.

The validated CSV files are not required when restoring the complete database archive.

## 4. Verify Backup Integrity

Run the following commands from the final_handoff directory.

Expected SHA-256: ab4edcbc40fd7ddb80f1a0aeaee44cbdd26572e5b0fde1c514154224b5ef8140

### macOS

```bash
shasum -a 256 "01_Database_Backup/youtube_research_20261126_234713_104639.dump"
```


### Linux

```bash
sha256sum "01_Database_Backup/youtube_research_20261126_234713_104639.dump"
```


### Windows PowerShell

```powershell
Get-FileHash "01_Database_Backup/youtube_research_20261126_234713_104639.dump" -Algorithm SHA256
```


Do not restore the archive if the checksum differs from the expected value.

## 5. Create an Empty Database

Replace YOUR_DB_USER with your PostgreSQL username. Adjust the host and port if required.

Use a new database name to avoid modifying an existing database.

```bash
createdb -h localhost -p 5432 -U YOUR_DB_USER --template=template0 --encoding=UTF8 youtube_research_local
```


The local database must be empty before restoration. Locale and collation settings may differ across systems.

## 6. Restore the Database

```bash
pg_restore -h localhost -p 5432 -U YOUR_DB_USER --dbname=youtube_research_local --no-owner --no-privileges --no-tablespaces --exit-on-error --single-transaction "01_Database_Backup/youtube_research_20261126_234713_104639.dump"
```


The archive restores the research schema, table data, constraints and indexes.

Do not execute the standalone CREATE TABLE scripts before restoring the complete archive.

## 7. Connect to the Database

```bash
psql -h localhost -p 5432 -U YOUR_DB_USER -d youtube_research_local
```


```sql
SET search_path TO youtube, public;
SET TIME ZONE 'America/New_York';
```


## 8. Verify the Restored Database

```sql
SELECT current_database();

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'youtube'
AND table_type = 'BASE TABLE'
ORDER BY table_name;
```


Expected physical tables: 9.

Run the following record count checks.

### categories

```sql
SELECT COUNT(*) FROM youtube.categories;
```


Expected records: 32

### channels

```sql
SELECT COUNT(*) FROM youtube.channels;
```


Expected records: 10,086

### videos

```sql
SELECT COUNT(*) FROM youtube.videos;
```


Expected records: 19,720

### channel_snapshots

```sql
SELECT COUNT(*) FROM youtube.channel_snapshots;
```


Expected records: 10,153

### trending_snapshots

```sql
SELECT COUNT(*) FROM youtube.trending_snapshots;
```


Expected records: 53,739

### control_snapshots

```sql
SELECT COUNT(*) FROM youtube.control_snapshots;
```


Expected records: 3,182

### comments

```sql
SELECT COUNT(*) FROM youtube.comments;
```


Expected records: 4,237,654

### comment_states

```sql
SELECT COUNT(*) FROM youtube.comment_states;
```


Expected records: 29,691

### control_matches

```sql
SELECT COUNT(*) FROM youtube.control_matches;
```


Expected records: 12,636

## 9. Restoration Limitations

- The archive contains the research database, not the entire PostgreSQL cluster.

- Original database ownership and privileges are not reproduced by the recommended restore command.

- Local authentication and database roles must be configured by each user.

- Cross-platform restoration has not been independently tested.

- Standalone SQL deployment has not been independently tested in a separate fresh database.

- Restoring the verified archive is the recommended database reconstruction method.

- Historical notebooks contain local absolute paths that must be adjusted before rerunning.
