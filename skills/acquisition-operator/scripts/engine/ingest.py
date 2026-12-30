"""Normalize aggregate channel exports with evidence, without copying extra columns."""

from pathlib import Path
import csv
from .core import read, require, validate, write
from .team import stamp


def preview(root, file):
    path = Path(file)
    require(path.stat().st_size <= 2_000_000, "Input exceeds 2 MB")
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    else:
        rows = read(path)
    require(
        isinstance(rows, list) and 0 < len(rows) <= 50, "Expected 1–50 aggregate rows"
    )
    brief = read(root / "brief.json")
    for row in rows:
        evidence = {key: row[key] for key in ("id", "date", "source", "fact")}
        brief.setdefault("evidence", []).append(evidence)
        counts = {k: int(str(row[k])) for k in ("entry", "middle", "outcome")}
        brief.setdefault("observations", []).append(
            dict(cohort=row["cohort"], source_id=row["id"], **counts)
        )
    return validate(brief)


def apply(root, file, approved):
    value = preview(root, file)
    require(approved, "Preview first, then pass --approve-update to import local data")
    path = root / "brief.json"
    require(not path.is_symlink(), "Use a regular brief file")
    version = stamp()
    write(root / ("before-" + version + ".json"), read(path))
    temp = root / ("pending-" + version + ".json")
    write(temp, value)
    temp.replace(path)
    return dict(
        backup="before-" + version + ".json", observations=len(value["observations"])
    )
