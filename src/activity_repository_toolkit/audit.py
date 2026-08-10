"""Deterministic audits for normalized CSV research repositories."""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        return headers, list(reader)


def audit_repository(root: str | Path) -> dict[str, Any]:
    root = Path(root).resolve()
    config_path = root / "activity-repository.json"
    findings: list[Finding] = []

    if not config_path.is_file():
        return {
            "status": "FAIL",
            "repository": str(root),
            "summary": {"errors": 1, "warnings": 0},
            "statistics": {},
            "findings": [asdict(Finding("ERROR", "CONFIG_MISSING", "activity-repository.json is missing"))],
        }

    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "status": "FAIL",
            "repository": str(root),
            "summary": {"errors": 1, "warnings": 0},
            "statistics": {},
            "findings": [asdict(Finding("ERROR", "CONFIG_INVALID", str(exc)))],
        }

    for required in config.get("required_paths", []):
        if not (root / required).exists():
            findings.append(Finding("ERROR", "REQUIRED_PATH_MISSING", f"Missing required path: {required}"))

    tables: dict[str, dict[str, Any]] = {}
    row_counts: dict[str, int] = {}
    key_sets: dict[str, set[str]] = {}

    for table in config.get("tables", []):
        name = table["name"]
        path = root / table["path"]
        if not path.is_file():
            findings.append(Finding("ERROR", "TABLE_MISSING", f"{name}: {table['path']} is missing"))
            continue
        try:
            headers, rows = _read_csv(path)
        except (OSError, csv.Error, UnicodeError) as exc:
            findings.append(Finding("ERROR", "TABLE_UNREADABLE", f"{name}: {exc}"))
            continue

        tables[name] = {"definition": table, "headers": headers, "rows": rows}
        row_counts[name] = len(rows)
        duplicates = sorted({header for header in headers if headers.count(header) > 1})
        if duplicates:
            findings.append(Finding("ERROR", "DUPLICATE_HEADERS", f"{name}: {', '.join(duplicates)}"))

        missing_headers = [field for field in table.get("required_fields", []) if field not in headers]
        if missing_headers:
            findings.append(Finding("ERROR", "REQUIRED_FIELDS_MISSING", f"{name}: {', '.join(missing_headers)}"))
        for field in table.get("required_fields", []):
            if field not in headers:
                continue
            blank_rows = [str(index + 2) for index, row in enumerate(rows) if not row.get(field, "").strip()]
            if blank_rows:
                findings.append(Finding("ERROR", "REQUIRED_VALUE_BLANK", f"{name}.{field}: blank at CSV rows {', '.join(blank_rows[:10])}"))

        primary_key = table.get("primary_key")
        if primary_key and primary_key in headers:
            values = [row.get(primary_key, "").strip() for row in rows]
            blank_rows = [str(index + 2) for index, value in enumerate(values) if not value]
            if blank_rows:
                findings.append(Finding("ERROR", "PRIMARY_KEY_BLANK", f"{name}.{primary_key}: blank at CSV rows {', '.join(blank_rows[:10])}"))
            repeated = sorted(value for value, count in Counter(values).items() if value and count > 1)
            if repeated:
                findings.append(Finding("ERROR", "PRIMARY_KEY_DUPLICATE", f"{name}.{primary_key}: {', '.join(repeated[:10])}"))
            pattern = table.get("id_pattern")
            invalid = [value for value in values if value and pattern and not re.fullmatch(pattern, value)]
            if invalid:
                findings.append(Finding("ERROR", "PRIMARY_KEY_SHAPE", f"{name}.{primary_key}: {', '.join(invalid[:10])}"))
            key_sets[name] = {value for value in values if value}

        for field, allowed in table.get("controlled_values", {}).items():
            if field not in headers:
                continue
            invalid = sorted({row.get(field, "").strip() for row in rows if row.get(field, "").strip() not in allowed})
            if invalid:
                findings.append(Finding("ERROR", "CONTROLLED_VALUE_INVALID", f"{name}.{field}: {', '.join(invalid[:10])}"))

    for relation in config.get("foreign_keys", []):
        source = tables.get(relation["from_table"])
        target_keys = key_sets.get(relation["to_table"])
        if not source or target_keys is None:
            continue
        field = relation["from_field"]
        unresolved = sorted({row.get(field, "").strip() for row in source["rows"] if row.get(field, "").strip() and row.get(field, "").strip() not in target_keys})
        if unresolved:
            findings.append(Finding("ERROR", "FOREIGN_KEY_UNRESOLVED", f"{relation['from_table']}.{field}: {', '.join(unresolved[:10])}"))

    for rule in config.get("coverage_rules", []):
        root_keys = key_sets.get(rule["root_table"], set())
        linked = tables.get(rule["linked_table"])
        if not linked:
            continue
        field = rule["linked_field"]
        covered = {row.get(field, "").strip() for row in linked["rows"] if row.get(field, "").strip()}
        missing = sorted(root_keys - covered)
        if missing:
            severity = rule.get("severity", "WARNING")
            findings.append(Finding(severity, "COVERAGE_MISSING", f"{rule['linked_table']} lacks links for: {', '.join(missing[:10])}"))

    errors = sum(item.severity == "ERROR" for item in findings)
    warnings = sum(item.severity == "WARNING" for item in findings)
    status = "FAIL" if errors else "PASS_WITH_WARNINGS" if warnings else "PASS"
    return {
        "status": status,
        "repository": str(root),
        "summary": {"errors": errors, "warnings": warnings},
        "statistics": {"table_rows": row_counts},
        "findings": [asdict(item) for item in findings],
    }
