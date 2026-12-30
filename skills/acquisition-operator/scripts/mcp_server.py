"""Optional stdio MCP tools. No filesystem arguments, provider calls or marketing actions."""

from mcp.server.fastmcp import FastMCP
from engine.catalog import MODES, ROLES, ROUTES, RUBRIC, route
from engine.core import analyze, assess, sample, CASES
from engine.team import task
from audit import run
from datetime import date

server = FastMCP("Acquisition Operator")


@server.tool()
def catalog() -> dict:
    """List cases, role IDs, command paths, modes and assessment rubric."""
    return dict(
        cases=list(CASES), roles=ROLES, commands=ROUTES, modes=MODES, rubric=RUBRIC
    )


@server.tool()
def team_plan(command: str, case: str, mode: str = "consultant") -> dict:
    """Get ordered stages and per-role prompts. The host chooses how to execute."""
    if case not in CASES:
        raise ValueError("Unknown business model")
    stages = route(command, mode, case)
    return dict(
        stages=stages, prompts={k: task(k, mode) for stage in stages for k in stage}
    )


@server.tool()
def exercise(case: str) -> dict:
    """Return a fictional 30-day brief without its answer."""
    return sample(case)


@server.tool()
def scenarios(brief: dict) -> dict:
    """Calculate reach, capacity, sensitivity and supplied cohort rates."""
    return analyze(brief)


@server.tool()
def assessment(ratings: dict) -> dict:
    """Apply the nine weighted criteria to reviewer ratings with evidence."""
    return assess(ratings)


@server.tool()
def audit_organizations(
    records: list[dict],
    evidence: list[dict],
    as_of: str,
    suppressions: list[dict],
    crm: list[dict],
) -> dict:
    """Evaluate supplied organizations only. No lookups, sends or CRM writes."""
    return run(records, evidence, date.fromisoformat(as_of), crm, suppressions)


@server.tool()
def presales_review(
    business: dict,
    accounts: list[dict],
    pages: list[dict],
    crm: list[dict],
    suppressions: list[dict],
) -> dict:
    """Run pre-sales on host-provided current page excerpts. No outbound connections."""
    from engine.presales import prepare
    from engine.public_page import sourced

    if business.get("calling_code") and business.get("trunk"):
        for row in accounts:
            row.setdefault("calling_code", business["calling_code"])
            row.setdefault("trunk", business["trunk"])
    business.update(
        crm_snapshot=bool(crm),
        suppressions=bool(suppressions),
        source_mode="host excerpts only",
    )
    return prepare(business, accounts, sourced(accounts, pages), crm, suppressions)


if __name__ == "__main__":
    server.run(transport="stdio")
