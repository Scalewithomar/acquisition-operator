"""Build a standalone lab or a project-specific snapshot without remote assets."""

from pathlib import Path
from .core import sample, analyze, CASES, read, dump
from .catalog import RUBRIC, ROLES, route


def render(root=None, b=None):
    cases = {k: sample(k) for k in CASES} if b is None else {b["case"]: b}
    runs = (
        []
        if not root
        else [
            read(f)
            for f in sorted((root / "runs").glob("*/summary.json"), reverse=True)[:10]
        ]
    )
    grade = (
        []
        if not root
        else [
            read(f)
            for f in sorted((root / "assessments").glob("*.json"), reverse=True)[:2]
        ]
    )
    bundles = {
        k: dict(
            name=v["name"],
            goal=v["goal"],
            inputs=v["inputs"],
            fictional=v["fictional"],
            analysis=analyze(v),
            flow=route("run-team", case=k),
        )
        for k, v in cases.items()
    }
    data = dict(cases=bundles, runs=runs, grades=grade, roles=ROLES, rubric=RUBRIC)
    template = Path(__file__).with_name("lab.html").read_text(encoding="utf8")
    return template.replace(
        "__PAYLOAD__",
        dump(data)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026"),
    )
