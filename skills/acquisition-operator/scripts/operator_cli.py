"""Acquisition Operator 3.0 · one portable entry point."""

import argparse, sys, os
from pathlib import Path
from engine.core import (
    CASES,
    read,
    write,
    dump,
    sample,
    validate,
    assess,
    analyze,
    require,
)
from engine.catalog import MODES, ROLES, RUBRIC, ROUTES, route
from engine.team import workspace, memory, note, stamp, run, preflight, task


def mode_for(command, mode):
    return mode or {
        "teach": "learning",
        "challenge-me": "coach",
        "assess": "coach",
    }.get(command, "consultant")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("catalog")
    q = sub.add_parser(
        "presales",
        help="Execute one account research batch and export private HTML, CSV and JSON",
    )
    q.add_argument("project", type=Path)
    q.add_argument("--out", type=Path, required=True)
    q.add_argument(
        "--live", action="store_true", help="Read the approved public HTTPS pages once"
    )

    q.add_argument(
        "--sheet-range",
        help="Read the specified Google Sheets account range instead of accounts.json",
    )
    q.add_argument(
        "--crm-range",
        help="Check this Google Sheets CRM range alongside any local CRM snapshot",
    )
    q = sub.add_parser("sample")
    q.add_argument("case", choices=CASES)
    q = sub.add_parser("route")
    q.add_argument("command")
    q.add_argument("--mode", choices=MODES)
    q.add_argument("--case", choices=CASES)
    q = sub.add_parser("role")
    q.add_argument("role", choices=ROLES)
    q.add_argument("--mode", choices=MODES, default="consultant")
    for action in (
        "preview",
        "import",
        "init",
        "analyze",
        "note",
        "memory",
        "run",
        "grade",
        "dashboard",
        "review",
    ):
        q = sub.add_parser(action)
        q.add_argument("workspace", type=Path)
        if action in ("preview", "import"):
            q.add_argument("file")
            if action == "import":
                q.add_argument("--approve-update", action="store_true")
        elif action == "init":
            a = q.add_mutually_exclusive_group(required=True)
            a.add_argument("--case", choices=CASES)
            a.add_argument("--brief", type=Path)
        elif action == "note":
            q.add_argument("kind")
            q.add_argument("message")
        elif action == "grade":
            q.add_argument("ratings")
        elif action == "run":
            q.add_argument("command")
            q.add_argument("--mode", choices=MODES)
            q.add_argument(
                "--provider",
                choices=["offline", "ollama", "compatible"],
                default="offline",
            )
            q.add_argument("--model")
            q.add_argument("--workers", type=int, default=2)
            q.add_argument("--max-calls", type=int, default=10)
            q.add_argument("--max-tokens", type=int, default=1200)
            q.add_argument("--timeout", type=int, default=90)
            q.add_argument("--level", type=int, choices=range(5), default=2)
            q.add_argument("--allow-remote", action="store_true")
            q.add_argument("--approve-cycle", action="store_true")
    a = p.parse_args()
    op = a.action
    if op == "presales":
        from engine.presales import execute

        return execute(a.project, a.out, a.live, a.sheet_range, a.crm_range)
    if op == "catalog":
        return dict(
            cases=list(CASES), roles=ROLES, commands=ROUTES, modes=MODES, rubric=RUBRIC
        )
    if op == "sample":
        return sample(a.case)
    if op == "route":
        command = a.command.lstrip("/")
        return route(command, mode_for(command, a.mode), a.case)
    if op == "role":
        return dict(instructions=task(a.role, a.mode))
    if op == "init":
        b = validate(read(a.brief) if a.brief else sample(a.case))
        root = workspace(a.workspace, True)
        write(root / "brief.json", b)
        return dict(created=str(root), fictional=b["fictional"])
    root = workspace(a.workspace)
    if op in ("preview", "import"):
        from engine.ingest import preview, apply

        return (
            preview(root, a.file)
            if op == "preview"
            else apply(root, a.file, a.approve_update)
        )
    if op == "note":
        return note(root, a.kind, a.message)
    if op == "memory":
        return memory(root)
    if op == "grade":
        out = assess(read(a.ratings))
        old = sorted((root / "assessments").glob("*.json"))
        out["change"] = out["score"] - read(old[-1])["score"] if old else None
        write(root / "assessments" / (stamp() + ".json"), out)
        return out
    if op == "review":
        reviews = [read(f) for f in sorted((root / "runs").glob("*/summary.json"))]
        return dict(runs=reviews, open_holds=[v["id"] for v in reviews if v["hold"]])
    b = validate(read(root / "brief.json"))
    if op == "analyze":
        return analyze(b)
    if op == "dashboard":
        from engine.dashboard import render

        path = root / ("dashboard-" + stamp() + ".html")
        write(path, render(root, b))
        return str(path)
    command = a.command.lstrip("/")
    mode = mode_for(command, a.mode)
    require(1 <= a.timeout <= 600, "Timeout must be between 1 and 600 seconds")
    config = preflight(
        b,
        command,
        mode,
        a.provider,
        a.model,
        a.level,
        a.max_calls,
        a.workers,
        a.max_tokens,
        a.allow_remote,
        a.approve_cycle,
    )
    folder, result = run(root, b, config, a.timeout)
    return dict(report=str(folder / "report.md"), summary=result)


def cli():
    if os.name == "posix":
        os.umask(0o077)
    try:
        print(dump(main()))
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        ArithmeticError,
        AttributeError,
    ) as e:
        sys.exit("Check request: " + str(e))


if __name__ == "__main__":
    cli()
