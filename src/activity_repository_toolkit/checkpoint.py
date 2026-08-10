"""Reproducible ZIP checkpoints with embedded SHA-256 manifests."""

from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


MANIFEST_NAME = "MANIFEST.sha256.json"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _members(root: Path, patterns: list[str]) -> list[Path]:
    found: set[Path] = set()
    for pattern in patterns:
        if pattern.endswith("/**"):
            base = root / pattern[:-3]
            candidates = base.rglob("*") if base.is_dir() else []
        else:
            candidates = root.glob(pattern)
        found.update(path for path in candidates if path.is_file() and ".git" not in path.parts)
    return sorted(found, key=lambda path: path.relative_to(root).as_posix())


def create_checkpoint(root: str | Path, output: str | Path) -> dict[str, Any]:
    root = Path(root).resolve()
    output = Path(output).resolve()
    config = json.loads((root / "activity-repository.json").read_text(encoding="utf-8"))
    patterns = config.get("checkpoint", {}).get("include", ["README.md", "activity-repository.json", "schema/**", "data/**"])
    members = _members(root, patterns)
    manifest_entries = []
    for path in members:
        data = path.read_bytes()
        manifest_entries.append({"path": path.relative_to(root).as_posix(), "bytes": len(data), "sha256": _sha256(data)})
    manifest = {
        "format": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "entries": manifest_entries,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in members:
            archive.write(path, path.relative_to(root).as_posix())
        archive.writestr(MANIFEST_NAME, json.dumps(manifest, indent=2) + "\n")
    verification = verify_checkpoint(output)
    if verification["status"] != "PASS":
        raise RuntimeError(f"Checkpoint verification failed: {verification}")
    return {"status": "PASS", "output": str(output), "files": len(members), "bytes": output.stat().st_size}


def verify_checkpoint(archive_path: str | Path) -> dict[str, Any]:
    archive_path = Path(archive_path).resolve()
    errors: list[str] = []
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            bad = archive.testzip()
            if bad:
                errors.append(f"ZIP CRC failure: {bad}")
            if MANIFEST_NAME not in archive.namelist():
                errors.append(f"Missing {MANIFEST_NAME}")
                return {"status": "FAIL", "archive": str(archive_path), "errors": errors}
            manifest = json.loads(archive.read(MANIFEST_NAME))
            expected = {entry["path"] for entry in manifest["entries"]}
            actual = set(archive.namelist()) - {MANIFEST_NAME}
            if expected != actual:
                errors.append("Manifest member list does not match ZIP members")
            for entry in manifest["entries"]:
                data = archive.read(entry["path"])
                if len(data) != entry["bytes"]:
                    errors.append(f"Size mismatch: {entry['path']}")
                if _sha256(data) != entry["sha256"]:
                    errors.append(f"SHA-256 mismatch: {entry['path']}")
    except (OSError, zipfile.BadZipFile, KeyError, json.JSONDecodeError) as exc:
        errors.append(str(exc))
    return {"status": "FAIL" if errors else "PASS", "archive": str(archive_path), "errors": errors}
