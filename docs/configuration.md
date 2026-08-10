# Configuration reference

`activity-repository.json` is the repository contract. Paths are relative to the repository root.

## Top-level keys

- `format_version`: configuration format version.
- `required_paths`: files or directories that must exist.
- `tables`: CSV table definitions.
- `foreign_keys`: cross-table relationships.
- `coverage_rules`: expected linked-table coverage for root records.
- `checkpoint.include`: glob patterns included in a checkpoint.

## Table definition

```json
{
  "name": "activities",
  "path": "data/activities.csv",
  "primary_key": "activity_id",
  "id_pattern": "ACT-[0-9]{4}",
  "required_fields": ["activity_id", "canonical_name", "status"],
  "controlled_values": {
    "status": ["Candidate", "Canonical", "Excluded"]
  }
}
```

`id_pattern` is a Python regular expression matched against the entire value. Every primary key must be nonblank and unique.

## Foreign key

```json
{
  "from_table": "sources",
  "from_field": "activity_id",
  "to_table": "activities"
}
```

The target table's declared primary key is used. Blank optional foreign keys are ignored; populated values must resolve.

## Coverage rule

```json
{
  "root_table": "activities",
  "linked_table": "sources",
  "linked_field": "activity_id",
  "severity": "WARNING"
}
```

This reports root records with no corresponding linked row. Use `ERROR` only when missing coverage must block a release.

## Checkpoint inclusion

```json
{
  "checkpoint": {
    "include": ["README.md", "activity-repository.json", "schema/**", "data/**"]
  }
}
```

Generated checkpoints include `MANIFEST.sha256.json`, listing every payload path, byte size, and SHA-256 digest. The `verify` command checks the ZIP CRC, member set, sizes, and hashes.

