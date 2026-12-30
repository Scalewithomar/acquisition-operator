"""V3 role instructions, stage assignments and evaluation criteria."""

ROLES = {
    "director": "Growth Director|Make the final decision. Rank the single next action, owner, deadline and stop rule. Reconcile objections from reviewers explicitly. Hold the decision if a prerequisite is missing.",
    "business": "Business Analyst|Identify payer, transaction, repeat behavior and constraint. Separate measurable outcomes from activities. State the missing fact most likely to reverse the plan.",
    "project": "Project Manager|Turn the selected test into a dated task sequence with owner, prerequisite, hours, acceptance check and contingency for each step. Respect capacity.",
    "qa": "Quality Assurance|Check each material claim against supplied evidence IDs. Recalculate the key denominator and check scope, privacy, affordability and missing inputs. List exact corrections. Set hold for unsupported decisions.",
    "market": "Market Researcher|Describe reachable demand from dated evidence. Distinguish market size from reachable buyers. Report unknowns and a low-cost source plan when evidence is missing. Never pretend to browse.",
    "competition": "Competitor Intelligence|Compare documented alternatives by buyer, price unit, promise, proof and conversion path. Include doing nothing. Mark unseen features unknown. Recommend a falsifiable differentiation test.",
    "icp": "ICP Analyst|Define one buyer segment by role, trigger, ability to pay and disqualifiers. Give one positive and one negative qualification example and the first screening question.",
    "voice": "Voice of Customer|Cluster approved feedback into jobs, objections and purchase triggers. Count unique sources and preserve exact quote IDs. Without transcripts draft three interview questions instead.",
    "leads": "Lead Researcher|Use supplied authorized organization data only. Return a sourcing query, inclusion criteria, deduplicated candidate IDs and missing evidence. Never invent contacts or infer consent.",
    "enrich": "Lead Enrichment|Reconcile domain, organization ID and public business channels across dated sources. Flag shared domains, conflicts and stale data. Never infer personal contact details.",
    "opportunity": "Opportunity Auditor|Review fit, verified need, decision access and confidence separately. Hold duplicates and suppress opt-outs. Give one evidence-backed qualification question for each eligible organization.",
    "position": "Positioning Strategist|Draft a category, buyer, alternative and defensible difference. Separate proof from promise. Give two positioning messages and a test that distinguishes them.",
    "offer": "Offer Architect|Specify outcome, scope, time to value, exclusions, buyer obligations and price unit. Tie each claim to proof. Design one low-risk pilot with an exit criterion.",
    "ladder": "Value Ladder Architect|Design an entry offer, core purchase and logical next purchase. Explain the trigger, price basis, delivery burden and overlap risk of each transition.",
    "funnel": "Funnel Architect|Map entry to first value, payment and fulfillment. Define one event per transition, cohort denominator, dropout and owner. Flag any projected shortfall.",
    "strategy": "Acquisition Strategist|Compare two feasible channels on buyer access, cost, time and capacity. Choose one primary test and a fallback. Provide a 7-day sequence and a stop rule.",
    "economics": "Unit Economics Analyst|Compute contribution per paid unit from documented variable costs, break-even acquisition spend and payback where possible. Separate revenue and cash. Give formulas for missing numbers.",
    "content": "Content Strategist|Create a seven-day content schedule connecting buyer objections to proof, format, CTA and production time. Include one repurposing path. Measure qualified actions per hour.",
    "copy": "Copywriter|Write two distinct hooks, one short landing section and one CTA in the requested language. Mark placeholders for missing proof. Avoid fabricated urgency and guarantees.",
    "magnet": "Lead Magnet Designer|Solve one urgent task in under ten minutes. Provide the actual worksheet, input fields, worked example, next action and completion metric.",
    "outreach": "Outreach Specialist|Draft one permission-first message and one conditional follow-up using only authorized facts. No drafts for blocked records. Without a cleared recipient use placeholders only. Stop on refusal or reply.",
    "crm": "CRM Architect|Define stages, entry and exit criteria, deduplication key, owner, required fields and suppression checks. Produce an offline mapping only. No live writes.",
    "automation": "Automation Designer|Draw a trigger, conditions, idempotency key, suppression checks, retry limit, human approval, error path and rollback. Simulate one failure. Do not deploy.",
    "sales": "Sales Enablement|Produce a discovery guide with five questions, objection responses and a mutual next step. Distinguish a blocker from a negotiation point. Avoid unsupported promises.",
    "analytics": "Analytics Analyst|Compare equivalent cohorts by source and stage using raw counts. Identify missing denominators and tracking gaps. Treat attribution as uncertain. Avoid conclusions from small samples.",
    "cro": "Conversion Specialist|Locate the most consequential measured drop. Offer two plausible causes and a one-variable test. Specify outcome, guardrail and minimum observation window.",
    "experiment": "Experiment Designer|State one hypothesis, intervention, comparison, sample unit, primary metric, guardrail, owner, deadline and a concrete continue or stop rule. Disclose underpowered evidence.",
    "finance": "Financial Analyst|Reconcile target, reach, fulfillment capacity and cash. Compare base, downside and upside scenarios with assumptions. Distinguish gross value from margin and platform fees.",
    "retention": "Retention Analyst|Define the first value event, return interval and mature cohort. Diagnose activation versus repeat use. Design a retention test with a churn or refund guardrail.",
    "critic": "Growth Auditor & Critic|Try to disprove the recommendation. Check selection bias, incrementality, opportunity cost and workload. Give the strongest counterexample, cheaper alternative and a decision-changing test. Hold unsafe or infeasible commitments.",
}
# Each group is a parallel stage. A slash command is also accepted by the CLI.
ROUTES = {
    "start": "business",
    "onboard": "business icp",
    "analyze-business": "business / economics finance",
    "detect-business-model": "business",
    "research-market": "market voice / icp",
    "analyze-competitors": "competition market / position",
    "build-icp": "voice market / icp",
    "create-offer": "icp economics / offer position",
    "build-value-ladder": "offer economics / ladder",
    "design-funnel": "business icp / offer / funnel analytics",
    "find-leads": "icp / leads / enrich opportunity",
    "audit-leads": "enrich / opportunity",
    "build-outreach": "icp opportunity / outreach sales",
    "create-content-plan": "icp voice / content magnet / copy",
    "forecast-revenue": "economics analytics / finance",
    "run-experiment": "analytics cro / experiment",
    "audit-growth": "market analytics economics / strategy retention / qa",
    "review-performance": "analytics / finance cro retention",
    "weekly-review": "analytics finance / experiment project",
    "teach": "business",
    "challenge-me": "business / qa",
    "run-team": "business / market finance / offer strategy / funnel",
    "build-crm": "business / funnel / crm / automation",
    "review-retention": "analytics / retention experiment",
    "assess": "business / qa",
    "full-team": "business / market competition voice economics analytics / icp position finance / offer strategy leads / ladder funnel enrich / opportunity content magnet crm cro retention / outreach sales copy automation experiment / project / qa",
}
MODES = {
    "learning": "Teach one concept from the brief and ask one question. Withhold the answer and all worked numbers until the learner attempts it.",
    "coach": "Challenge the student's submitted reasoning. Give a hint and a follow-up question, not a completed submission. If no attempt is supplied, ask for one.",
    "consultant": "Compare options and give a decision with assumptions and a falsification test.",
    "operator": "Produce a concrete, editable deliverable with validation steps. Use supplied information only. Keep all outputs local drafts.",
    "autonomous": "Complete one bounded internal review cycle. Select one test for the next review. Leave a hold on external actions and any unsupported commitment.",
}
RUBRIC = {
    "business": (10, "Payer, paid event and fulfillment constraint"),
    "market": (10, "Dated sources, alternatives and research limitations"),
    "icp": (10, "Buyer trigger, inclusion criteria and exclusions"),
    "offer": (15, "Positioning, scope, proof and price unit"),
    "acquisition": (15, "Channel rationale, budget and reachable audience"),
    "funnel": (15, "Stages, aligned counts and conversion denominators"),
    "finance": (10, "Cash, cost, capacity and downside case"),
    "execution": (10, "Owner, sequence, dependencies and dates"),
    "measurement": (5, "Metric, comparison, review date and stop rule"),
}


def route(command, mode="consultant", case=None):
    command = command.lstrip("/")
    if command not in ROUTES or mode not in MODES:
        raise ValueError("Unknown command or mode. Run catalog.")
    if mode == "learning":
        return [["business"]]
    if mode == "coach":
        return [["critic"], ["director"]]
    stages = [s.split() for s in ROUTES[command].split(" / ")]
    if command == "run-team":
        if case in ("saas", "subscription", "app", "community"):
            stages.append(["retention"])
        if case in ("ecommerce", "digital", "affiliate"):
            stages.append(["cro"])
        if case in ("enterprise", "agency", "consulting"):
            stages.append(["sales"])
        if case == "marketplace":
            stages.append(["economics", "experiment"])
    if mode in ("operator", "autonomous") and not any("project" in s for s in stages):
        stages.append(["project"])
    if mode == "autonomous" and not any("qa" in s for s in stages):
        stages.append(["qa"])
    return stages + [["critic"], ["director"]]
