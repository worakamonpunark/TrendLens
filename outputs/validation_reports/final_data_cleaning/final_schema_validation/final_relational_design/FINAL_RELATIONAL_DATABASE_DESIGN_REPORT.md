# Final Relational Database Design Report

## 1. Executive Summary

The revised relational database integrates trending and control video datasets into nine relational tables.

The final logical design contains 101 field definitions, nine primary key constraints, 16 foreign key constraints and [computed] expected target records.

## 2. Design Principles

- **Entity Integration**: Maintain unified video and channel entities across trending and control datasets.
- **Observational Grain**: Define an explicit observational grain for every relational table.
- **Historical Preservation**: Preserve observed channel identifiers, publication timestamps and category identifiers in video snapshot tables.
- **Comment Observation Preservation**: Preserve repeated comment observations using a composite primary key.
- **Referential Integrity**: Maintain valid relationships between entities, snapshots, comments and matches.
- **Missing Value Preservation**: Preserve meaningful missing values without unnecessary imputation.
- **Temporal Integrity**: Preserve original temporal information and distinguish confirmed timestamp semantics from unresolved assumptions.
- **Source Traceability**: Retain collection source and extraction date where required by the observational grain.
- **Analytical Readiness**: Support historical trending analysis, control comparisons and sentiment analysis.
- **Implementation Reproducibility**: Maintain consistent schema definitions, data dictionaries, ERDs and PostgreSQL scripts.

## 3. Final Relational Tables

| Table | Fields | Foreign Keys | Expected Records |
|---|---:|---:|---:|
| categories | 2 | 0 | 32 |
| channels | 6 | 0 | 11,071 |
| videos | 15 | 2 | 22,829 |
| channel_snapshots | 7 | 1 | 11,144 |
| trending_snapshots | 18 | 3 | 63,187 |
| control_snapshots | 14 | 3 | 3,182 |
| comments | 14 | 1 | 4,772,618 |
| comment_states | 5 | 1 | 35,538 |
| control_matches | 20 | 5 | 12,636 |
| **Total** | **101** | **16** | **[computed]** |

## 4. Schema Revisions

### SR-01: Comment Observation Preservation

The comments primary key is revised to (comment_id, source, extraction_date). This preserves all [computed] comment observations.

### SR-02: Comment Temporal Constraint

A total of 159 comment observations have publication dates later than their recorded collection dates in America/New_York.

The original dates and timestamps are preserved. The proposed replacement of the strict CHECK constraint with diagnostic validation remains pending resolution.

### SR-03: Historical Category Preservation

The trending_snapshots and control_snapshots tables include observed_category_id as a required INTEGER field referencing categories.category_id.

## 5. Relationship Architecture

- 16 physical one-to-many relationships.
- Six identifying relationships.
- Ten non-identifying relationships.
- One logical self-referencing many-to-many relationship.
- One matching junction table: control_matches.

## 6. Entity Relationship Diagrams

- [Overview ERD](erd/final_overview_erd.md)
- [Detailed ERD](erd/final_detailed_erd.md)

The overview ERD contains 28 key attributes. The detailed ERD contains all 101 attributes.

## 7. Final Loading Sequence

1. categories (32 records)
2. channels (11,071 records)
3. videos (22,829 records)
4. channel_snapshots (11,144 records)
5. trending_snapshots (63,187 records)
6. control_snapshots (3,182 records)
7. comments (4,772,618 records)
8. comment_states (35,538 records)
9. control_matches (12,636 records)

The loading architecture contains three dependency levels and no circular foreign key dependencies.

PostgreSQL COPY is the selected loading method. The proposed full loading operation uses a controlled transaction with constraint enforcement and rollback.

## 8. Analytical Limitations

- Repeated comment observations must be distinguished from globally unique comments.
- Global video metrics must not be summed across regional trending observations without reconciliation.
- Control video observation intervals are irregular.
- Missing sentiment values must not be interpreted as neutral sentiment.
- Historical matching eligibility has not been independently reconstructed.
- The timezone of control_channel_data_ts remains unconfirmed.
- Original temporal exceptions are retained and documented.

## 9. Design Verification

| Verification Stage | Checks | Passed | Failed |
|---|---:|---:|---:|
| Table Overview | 15 | 15 | 0 |
| Detailed Table Schema | 18 | 18 | 0 |
| Data Dictionary | 20 | 20 | 0 |
| Relationship Design | 18 | 18 | 0 |
| Entity Relationship Diagram | 16 | 16 | 0 |
| Loading Dependency Design | 19 | 19 | 0 |
| **Total** | **106** | **106** | **0** |

## 10. Documentation Deliverables

- Consolidated relational schema and data dictionary.
- Nine individual table schemas.
- Nine individual table data dictionaries.
- Primary and foreign key registries.
- Relationship and cardinality documentation.
- Two ERD versions and four ERD source files.
- Loading dependency and execution documentation.
- Schema revision and limitation registers.
- Consolidated verification and export reports.

## 11. Final Status

**Final Relational Database Design: COMPLETE WITH REQUIRED FOLLOW-UP**

The revised logical design is documented and structurally verified. Mermaid rendering has not been independently verified by the notebook checks.

Physical PostgreSQL schema migration, final data validation and full database loading remain pending.

SR-02 must be resolved before full database loading.
