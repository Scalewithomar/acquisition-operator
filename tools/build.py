"""Rebuild public documentation and the two portable student entry points."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "skills" / "acquisition-operator"
sys.path[:0] = [str(S / "scripts"), str(ROOT)]
from engine.catalog import ROLES, ROUTES, MODES, route, RUBRIC
from engine.models import GUIDES, EXTRA
from funnel import CASES, plan
from engine.dashboard import render
from portable.build import build


def save(p, s):
    p.write_text(s.strip() + "\n", encoding="utf8")


intro = """# Growth team operating guide

## Dispatch

For a natural-language request, choose the closest command. If unclear, use /start and ask which decision the user wants to make. Slash commands are conventions in chat. Python accepts the command with or without the leading slash.

For every specialist return a finding, a usable deliverable, a risk, a next step, supporting evidence IDs and a hold flag. Use only the supplied evidence. A missing source is an unknown. Each specialist sees the same brief and prior stages. Do not combine different clients' evidence.

## Modes

"""
for k, v in MODES.items():
    intro += f"- **{k}** · {v}\n"
intro += """
## Routes

A plus joins concurrent roles. An arrow marks a dependency. The table shows consultant routes. The final two roles challenge the plan and take a decision. A hold persists even if the director disagrees. For /run-team append a retention check for recurring software, boxes, apps and communities, conversion review for stores, digital sales and affiliates, sales enablement for services with a selling process, and economics plus a test for marketplaces. Insert these before the critic.

In learning mode run only the business tutor. Coach mode uses critic then director. Operator mode adds project management if absent. Autonomous adds project management and QA if absent and runs one local review only. The CLI defaults /teach to learning and /challenge-me and /assess to coach. Use grade for rubric arithmetic.

| Command | Ordered stages |
| --- | --- |
"""
for k in ROUTES:
    intro += "| /" + k + " | " + " → ".join(" + ".join(s) for s in route(k)) + " |\n"
intro += """
## Specialist assignments

"""
for k, v in ROLES.items():
    name, job = v.split("|")
    intro += f"### {name} · {k}\n\n{job}\n\n"
intro += """## Assessment

For each criterion, rate 0 for missing evidence, 1 for an unsupported assertion, 2 for partial support, 3 for a usable answer with a stated limitation and 4 for a complete, checkable answer. Record a reference to the student's work, one correction and a next check. Calculate each contribution as weight × rating ÷ 4. Sum out of 100. Review the three largest point gaps before the next attempt.

| ID | Weight | Evidence expected |
| --- | ---: | --- |
"""
for k, (w, c) in RUBRIC.items():
    intro += f"| {k} | {w} | {c} |\n"
save(S / "references/team.md", intro)
p = S / "references/classroom.md"
s = p.read_text()
prefix = s.split("## More revenue models")[0].split("## Apply it to your business")[0]
tail = s[s.index("## Apply it to your business") :]
notes = {
    "consulting": "Four extra referrals bring the total to 40. Compare partner sources by collected fees per referral.",
    "subscription": "Holding five boxes leaves 40 for new customers. Check shipping margin before promising a discount.",
    "local": "Ten more inquiries bring reach to 60. Verify that travel time still allows 18 completed jobs.",
    "enterprise": "Signed annual value does not tell you the collection date. Request the invoice schedule and cleared receipts.",
    "app": "The shortfall is 200 installs. Compare a guided first action with the existing flow before buying installs.",
    "creator": "Ten additional visits fill the gap of 10 intermediate actions. Measure paid renewals separately.",
    "affiliate": "At 80% approval, 15 approved orders need at least 19 provisional orders. Only count cleared commissions.",
    "community": "Current capacity allows 20 new members. Recruit moderation help or defer five starts.",
    "productized": "Find time for two additional packages, narrow scope or agree on later delivery. Check rework before raising volume.",
}
more = "## More revenue models\n\nUse the same 30-day assignment. Identify the paid event, calculate what the target requires and decide whether to increase reach.\n\n"
for k in EXTRA:
    a, b, c, target, r1, r2, reach, cap, price, metric = CASES[k]
    title, metrics, question = GUIDES[k]
    v = plan(k)
    limit = (
        f"Capacity is {cap} paid units."
        if cap is not None
        else "The delivery ceiling is unknown."
    )
    more += f"""### {title}

Calculator code `{k}`. Start with {reach:,} {a.replace("_", " ")}. Assume {r1}% reach {b.replace("_", " ")} and {r2}% of those become {c.replace("_", " ")}. Target {target} at ${price:,} per unit. {limit} {question}

<details>
<summary>Check the calculation and choose a test</summary>

You need {v["middle_needed"]:,} {b.replace("_", " ")} and {v["entry_needed"]:,} {a.replace("_", " ")}. At target, {metric.replace("_", " ")} would be ${v["value_at_target"]:,.2f}. {notes[k]} Track {metrics.lower()}. Pick one metric as a guardrail and define a stop rule before testing.
</details>

"""
save(p, prefix.rstrip() + "\n\n" + more + tail)
save(ROOT / "portable/acquisition-operator.md", build())
save(ROOT / "student-lab.html", render())
guide = "# Revenue model calculator reference\n\nAll defaults are fictional 30-day exercises in USD. Rates are percentages by transition. Capacity is measured in outcomes. A dash means unknown. For marketplace, the default fee is 12% of transaction value.\n\n| Case | Stages | Rates | Reach | Limit | Goal | Unit value | Metric |\n| --- | --- | --- | ---: | ---: | ---: | ---: | --- |\n"
for k, (a, b, c, n, r1, r2, v, l, f, m) in CASES.items():
    guide += f"| {k} | {a} → {b} → {c} | {r1}% × {r2}% | {v} | {l if l is not None else '—'} | {n} | {f} | {m} |\n"
guide += """
## Interpret the result

Round the required middle count up from target divided by the second rate as a fraction. Round entry up from that middle count divided by the first rate. A shortfall in reach is independent of a shortfall in delivery. Expected outcomes equal reach × both conversion fractions, capped at known capacity. Fractional projections are expectations. The cash or revenue figure at target is hypothetical even when capacity is insufficient.

The low and high scenarios multiply the **second** rate by 0.8 and 1.2, capped at 100%. This is a sensitivity check rather than a probability interval. Amounts use the supplied currency label without conversion. For the marketplace, count fees as the platform's value and report gross transaction value separately. A recurring monthly metric, contract value, deposit and collected cash have different time bases. Do not sum them across models.

For a hybrid business create separate workspaces and attribute each transaction once. When stages differ from all presets, use the manual workflow and document your own events. Keep the automated calculator limited to compatible three-stage funnels.
"""
save(ROOT / "docs/MODELS.md", guide)
