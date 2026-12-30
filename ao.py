"""Run from a source checkout. No package install required."""

from pathlib import Path
import sys

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parent / "skills" / "acquisition-operator" / "scripts"
    ),
)
from operator_cli import cli

if __name__ == "__main__":
    cli()
