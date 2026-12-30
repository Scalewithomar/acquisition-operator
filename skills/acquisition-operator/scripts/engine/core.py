"""Validated business scenarios and evidence-linked human assessment."""

from datetime import date, datetime, timezone
from decimal import Decimal
import json, math, re
from pathlib import Path
from funnel import CASES, plan
from .catalog import RUBRIC
from .models import GUIDES


def now():
    return datetime.now(timezone.utc)


def require(test, reason):
    if not test:
        raise ValueError(reason)


def read(p):
    p = Path(p)
    require(p.stat().st_size <= 2_000_000, "File exceeds 2 MB")
    return json.loads(
        p.read_text(encoding="utf-8-sig"),
        parse_constant=lambda v: require(False, "Invalid number"),
    )


def dump(x):
    return json.dumps(x, ensure_ascii=False, indent=2, allow_nan=False)


def write(path, data):
    with Path(path).open("x", encoding="utf8") as f:
        f.write(data if isinstance(data, str) else dump(data))


def text(v, limit=4000):
    return isinstance(v, str) and 0 < len(v.strip()) <= limit


def number(x):
    return type(x) in (float, int) and math.isfinite(x) and 0 <= x <= 10**12


def sample(case):
    require(case in CASES, "Unknown case")
    _, _, _, target, r1, r2, reach, cap, price, _ = CASES[case]
    params = dict(
        target=target,
        rate1=r1,
        rate2=r2,
        available=reach,
        capacity=cap,
        price=price,
        currency="USD",
    )
    if case == "marketplace":
        params["fee_pct"] = 12
    return dict(
        name=GUIDES[case][0],
        case=case,
        fictional=True,
        language="English",
        buyer="Define the paying segment in this exercise",
        goal=GUIDES[case][2],
        owner="Student",
        inputs=params,
        evidence=[],
        observations=[],
    )


def validate(b):
    require(
        isinstance(b, dict) and b.get("case") in CASES,
        "Select a supported business model",
    )
    require(
        set(b) <= set(sample(b["case"])) | {"variable_cost", "acquisition_budget"},
        "Unexpected brief fields. Keep credentials and raw exports out.",
    )
    for k in ("name", "goal", "owner", "language", "buyer"):
        require(text(b.get(k)), f"Provide {k}")
    require(type(b.get("fictional")) == bool, "Specify fictional true or false")
    case = b["case"]
    expected = set(sample(case)["inputs"])
    d = b.get("inputs")
    require(
        isinstance(d, dict) and set(d) == expected,
        "Expected explicit inputs: " + ", ".join(sorted(expected)),
    )
    for key in expected - {"currency"}:
        if key == "capacity" and d[key] is None:
            require(CASES[case][7] is None, "Specify delivery capacity for this model")
            continue
        require(number(d[key]), "Invalid numeric input: " + key)
        if key in ("available", "target", "capacity"):
            require(type(d[key]) == int, "Use whole counts")
    require(isinstance(d["currency"], str), "Currency label required")
    plan(case, **d)
    ids = set()
    for x in b.get("evidence", []):
        require(
            isinstance(x, dict)
            and set(x) == {"id", "source", "date", "fact"}
            and all(text(x.get(k)) for k in ("id", "source", "date", "fact")),
            "Evidence needs id, source, date, fact",
        )
        require(
            re.fullmatch("[A-Za-z0-9_-]{1,48}", x["id"]) and x["id"] not in ids,
            "Invalid or duplicate evidence ID",
        )
        require(date.fromisoformat(x["date"]) <= now().date(), "Future evidence")
        ids.add(x["id"])
    require(len(ids) <= 50, "At most 50 evidence rows")
    periods = set()
    for row in b.get("observations", []):
        require(
            set(row) == {"source_id", "cohort", "entry", "middle", "outcome"},
            "Unexpected observation fields",
        )
        require(
            row["source_id"] in ids and text(row["cohort"]),
            "Observation requires a cohort and evidence ID",
        )
        require(row["cohort"] not in periods, "Use distinct cohort labels")
        periods.add(row["cohort"])
        counts = [row[k] for k in ("entry", "middle", "outcome")]
        require(
            all(type(v) == int for v in counts)
            and counts[0] >= counts[1] >= counts[2] >= 0,
            "Invalid cohort counts",
        )
    for k in ("acquisition_budget", "variable_cost"):
        if k in b:
            require(number(b[k]), "Invalid " + k)
    return b


def analyze(b):
    validate(b)
    case = b["case"]
    d = b["inputs"]
    scenarios = {}
    for label, factor in (("low", 0.8), ("base", 1), ("high", 1.2)):
        args = dict(d)
        args["rate2"] = min(100, float(Decimal(str(d["rate2"])) * Decimal(str(factor))))
        scenarios[label] = plan(case, **args)
    base = scenarios["base"]
    issues = []
    if base["capacity_gap"]:
        issues.append("Delivery shortfall: " + str(base["capacity_gap"]))
    if base["entry_gap"]:
        issues.append("Reach shortfall: " + str(base["entry_gap"]))
    if base["capacity"] is None:
        issues.append("Delivery ceiling unknown")
    if not b.get("evidence"):
        issues.append("No sourced evidence. Treat inputs as assumptions.")
    if b["fictional"]:
        issues.append("Fictional exercise. Do not treat as performance.")
    cohorts = []
    for row in b.get("observations", []):
        a, m, z = (row[k] for k in ("entry", "middle", "outcome"))
        cohorts.append(
            dict(
                **row,
                rate1_pct=round(m * 100 / a, 2) if a else None,
                rate2_pct=round(z * 100 / m, 2) if m else None,
            )
        )
    economics = {}
    if "variable_cost" in b:
        gross = base["value_at_target"] / base["target"]
        margin = gross - b["variable_cost"]
        economics["contribution_per_unit_before_acquisition"] = round(margin, 2)
        if margin <= 0:
            issues.append("Nonpositive unit contribution on the selected value basis")
        if "acquisition_budget" in b:
            economics["budget_per_target_unit"] = round(
                b["acquisition_budget"] / d["target"], 2
            )
            economics["contribution_at_target_after_budget"] = round(
                margin * d["target"] - b["acquisition_budget"], 2
            )
            if economics["contribution_at_target_after_budget"] < 0:
                issues.append("Budget exceeds contribution at target")
    return dict(
        scenarios=scenarios,
        observed_cohorts=cohorts,
        unit_economics=economics,
        checks=issues,
        indicators=GUIDES[case][1],
        practice_question=GUIDES[case][2],
    )


def assess(sub):
    require(
        isinstance(sub, dict) and set(sub) == set(RUBRIC),
        "Supply exactly the nine rubric keys",
    )
    scores = {}
    for key, (weight, criterion) in RUBRIC.items():
        item = sub[key]
        require(
            isinstance(item, dict)
            and type(item.get("rating")) == int
            and 0 <= item["rating"] <= 4,
            "Rate 0–4 for " + key,
        )
        require(
            text(item.get("evidence")) and text(item.get("feedback")),
            "Give evidence and feedback for " + key,
        )
        scores[key] = dict(
            **item,
            points=weight * item["rating"] / 4,
            weight=weight,
            criterion=criterion,
        )
    return dict(
        basis="reviewer ratings",
        score=sum(x["points"] for x in scores.values()),
        maximum=100,
        priorities=sorted(
            (k for k, v in scores.items() if v["points"] < v["weight"]),
            key=lambda k: scores[k]["points"] - scores[k]["weight"],
        )[:3],
        items=scores,
    )
