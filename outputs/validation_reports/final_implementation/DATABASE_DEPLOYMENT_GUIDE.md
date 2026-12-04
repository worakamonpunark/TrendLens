# YouTube Research Database Deployment Guide

## 1. Requirements

- PostgreSQL 18.6 or a compatible PostgreSQL 18 version
- PostgreSQL command-line client (psql)
- Database and schema creation privileges
- UTF-8 database encoding
- Access to the SQL deployment scripts

## 2. Create the Database

Connect to the PostgreSQL maintenance database:

    psql -h localhost -p 5432 -U YOUR_USERNAME -d postgres

Create a new project database:

    CREATE DATABASE youtube_research
        WITH ENCODING 'UTF8'
        TEMPLATE template0;

Configure the project time zone:

    ALTER DATABASE youtube_research
        SET TimeZone TO 'America/New_York';

## 3. Create the Project Schema

Connect to the project database:

    \c youtube_research

Create the project schema:

    CREATE SCHEMA youtube;

Exit psql:

    \q

## 4. Execute the SQL Deployment Scripts

Navigate to the sql_scripts directory.

Execute the scripts in the following order:

    psql -X -v ON_ERROR_STOP=1 -h localhost -p 5432 -U YOUR_USERNAME -d youtube_research -f 01_create_tables.sql

    psql -X -v ON_ERROR_STOP=1 -h localhost -p 5432 -U YOUR_USERNAME -d youtube_research -f 02_create_constraints.sql

    psql -X -v ON_ERROR_STOP=1 -h localhost -p 5432 -U YOUR_USERNAME -d youtube_research -f 03_create_indexes.sql

Stop deployment if any command fails.

## 5. Expected Database Structure

- Database: youtube_research
- Schema: youtube
- Tables: 9
- Columns: 99
- Primary key constraints: 9
- Foreign key constraints: 14
- NOT NULL constraints: 75
- Domain CHECK constraints: 36
- Cross-field CHECK constraints: 10
- Total constraints: 144
- Primary key indexes: 9
- Additional indexes: 16
- Total indexes: 25

## 6. Verify the Database Structure

Run the read-only database structure verification
procedures in the implementation notebook.

Do not rerun database object creation cells against
an already deployed database.

## 7. Load the Validated Datasets

Use the historical loading manifest and the data
loading notebook.

The current historical dataset contains:

- 9 validated CSV files
- 864,736 records
- 99 columns across all tables

Use PostgreSQL COPY with explicit CSV options,
UTF-8 encoding, and the NULL marker \N.

## 8. Important Notes

- The SQL scripts are intended for a fresh deployment.
- The scripts are not designed to be idempotent.
- Each SQL script uses its own transaction.
- Stop immediately if a deployment script fails.
- Do not drop existing database objects automatically.
- Query performance must be evaluated after data loading.
- Successful static verification does not replace an
  independent deployment test.
