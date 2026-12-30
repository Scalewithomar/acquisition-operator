#!/usr/bin/env python3
"""Classroom example | offline sales review, optional local copy and host integration. Python 3.9+."""

import argparse, json, math, re, sys
from datetime import date, timedelta, datetime, timezone
from pathlib import Path
from collections import Counter
from urllib.request import Request, build_opener, ProxyHandler

stages = "contact reply qualified booked attended offered signed paid live".split()
sources = ("direct", "partner", "other")


def day(x):
    d = date.fromisoformat(x)
    if d.isoformat() != x:
        raise ValueError("Use YYYY-MM-DD")
    return d


# All rates and prices are fictional teaching inputs for one 30-day window.
# Each row tracks one population through two transitions.
CASES = {
    "saas": (
        "trials",
        "activated_workspaces",
        "paid_workspaces",
        24,
        40,
        20,
        300,
        30,
        25,
        "new_monthly_recurring_revenue",
    ),
    "ecommerce": (
        "product_visitors",
        "checkout_starts",
        "first_orders",
        60,
        8,
        50,
        1200,
        48,
        45,
        "gross_order_value",
    ),
    "agency": (
        "qualified_accounts",
        "proposals",
        "paid_projects",
        4,
        25,
        20,
        100,
        3,
        750,
        "initial_deposits",
    ),
    "cohort": (
        "registrations",
        "attendees",
        "paid_seats",
        30,
        60,
        25,
        160,
        24,
        200,
        "tuition_collected",
    ),
    "digital": (
        "landing_visitors",
        "sample_downloads",
        "paid_licenses",
        40,
        20,
        10,
        2400,
        None,
        29,
        "gross_license_sales",
    ),
    "marketplace": (
        "requests",
        "matches",
        "completed_transactions",
        60,
        75,
        80,
        120,
        70,
        100,
        "platform_fees",
    ),
}


from engine.models import EXTRA
CASES.update(EXTRA)

def plan(
    case,
    target=None,
    rate1=None,
    rate2=None,
    available=None,
    capacity=None,
    price=None,
    fee_pct=None,
    currency="USD",
):
    entry, middle, paid, *defaults, metric = CASES[case]
    target, rate1, rate2, available, capacity, price = [
        default if override is None else override
        for override, default in zip(
            (target, rate1, rate2, available, capacity, price), defaults
        )
    ]
    if not (
        0 < rate1 <= 100
        and 0 < rate2 <= 100
        and target > 0
        and available >= 0
        and (capacity is None or capacity >= 0)
        and math.isfinite(price)
        and price > 0
        and re.fullmatch("[A-Z]{3}|UNIT", currency)
    ):
        raise ValueError("Check rates, amounts, capacity and currency")
    if fee_pct is not None and case != "marketplace":
        raise ValueError("Only marketplace uses a platform fee")
    from decimal import Decimal, ROUND_CEILING

    def required(count, rate):
        return int(
            (Decimal(count) * 100 / Decimal(str(rate))).to_integral_value(
                rounding=ROUND_CEILING
            )
        )

    mid = required(target, rate2)
    needed = required(mid, rate1)
    projected = available * rate1 * rate2 / 10000
    result = dict(
        scenario_only=True,
        case=case,
        window_days=30,
        stages=[entry, middle, paid],
        target=target,
        rates_pct=[rate1, rate2],
        middle_needed=mid,
        entry_needed=needed,
        entry_available=available,
        entry_gap=max(0, needed - available),
        capacity=capacity,
        capacity_gap=None if capacity is None else max(0, target - capacity),
        projected_before_capacity=round(projected, 2),
        projected_after_capacity=round(
            projected if capacity is None else min(capacity, projected), 2
        ),
        currency=currency,
        unit_price=price,
        metric=metric,
    )
    value = Decimal(str(price)) * target
    if case == "marketplace":
        fee = 12 if fee_pct is None else fee_pct
        if not 0 <= fee <= 100:
            raise ValueError("Fee must be 0 to 100 percent")
        result.update(transaction_value_at_target=float(value), fee_pct=fee)
        value = value * Decimal(str(fee)) / 100
    result["value_at_target"] = float(value.quantize(Decimal("0.01")))
    return result


def empty(start, target=4, currency="UNIT"):
    return dict(start=start, target=target, currency=currency, accounts=[], activity=[])


def demo(start):
    data = empty(start, currency="USD")
    data["simulation"] = True
    for i, stage in enumerate(
        [
            "live",
            "paid",
            "offered",
            "attended",
            "booked",
            "qualified",
            "reply",
            "contact",
        ]
    ):
        row = dict(
            id="EX" + str(i),
            source=sources[i % 2],
            next=start,
            permission=i != 7,
            stop=i == 6,
        )
        row.update({k: start for k in stages[: stages.index(stage) + 1]})
        if "signed" in row:
            row.update(contract="A" + str(i), launch=start)
        if "paid" in row:
            row["amount"] = 750
        data["accounts"].append(row)
    data["activity"] = [dict(day=start, touches=12, minutes=30, spend=0)]
    return data


def ratio(a, b):
    return round(100 * a / b, 1) if b else None


def review(data, on):
    today = day(on)
    start = day(data["start"])
    end = start + timedelta(days=29)
    if today < start:
        raise ValueError("Review date precedes start")
    until = min(today, end)
    seen = set()
    contracts = set()
    due = []
    issues = []
    cash = 0
    events = Counter()
    groups = {s: Counter() for s in sources}
    for r in data["accounts"]:
        key = r["id"].strip().upper()
        if not re.fullmatch("[A-Z0-9_-]{1,32}", key) or key in seen:
            raise ValueError("Check duplicate or invalid account ID " + key)
        seen.add(key)
        if r["source"] not in sources:
            raise ValueError("Unknown first source")
        if any(type(r.get(k, False)) != bool for k in ("stop", "permission", "lost")):
            raise ValueError("Expected boolean flags")
        seq = [k for k in stages if r.get(k)]
        dates = [day(r[k]) for k in seq]
        if (
            not seq
            or seq != stages[: len(seq)]
            or dates != sorted(dates)
            or dates[0] < start
            or dates[-1] > today
        ):
            raise ValueError(
                key
                + " needs sequential, observed milestones from campaign start to review date"
            )
        if r.get("signed"):
            c = r.get("contract", "").strip().upper()
            if not c or c in contracts:
                raise ValueError("Missing/duplicate contract " + key)
            contracts.add(c)
            if not r.get("launch"):
                issues.append(key + " agree start date")
        if r.get("launch"):
            day(r["launch"])
        amount = r.get("amount", 0)
        if type(amount) != int or (amount <= 0 if r.get("paid") else amount != 0):
            raise ValueError("Check first receipt " + key)
        if data.get("simulation") and r.get("paid") and amount != 750:
            issues.append(key + " verify classroom first payment")
        if r.get("paid") and day(r["paid"]) <= until:
            cash += amount
        for k, d in zip(seq, dates):
            if d <= until:
                groups[r["source"]][k] += 1
                if d >= until - timedelta(days=6):
                    events[k] += 1
        if r.get("next"):
            day(r["next"])
        if r.get("stop") or r.get("lost") or r.get("live"):
            continue
        if r.get("paid"):
            if r.get("launch") and day(r["launch"]) <= today:
                issues.append(key + " check implementation readiness")
            continue
        if not r.get("next"):
            issues.append(key + " missing next date")
        elif day(r["next"]) <= today:
            due.append(
                (
                    r["next"],
                    key,
                    seq[-1],
                    "draft only" if r.get("permission") else "internal review only",
                )
            )
    counts = {k: sum(g[k] for g in groups.values()) for k in stages}
    activity = Counter()
    days = set()
    for a in data.get("activity", []):
        d = day(a["day"])
        if d in days or d < start or d > today:
            raise ValueError("Invalid/duplicate action date")
        days.add(d)
        for k in ("touches", "minutes", "spend"):
            if type(a[k]) != int or a[k] < 0:
                raise ValueError("Invalid daily " + k)
            if d <= until:
                activity[k] += a[k]

    def summary(g):
        return dict(
            **{k: g[k] for k in stages},
            booking_per_contact_pct=ratio(g["booked"], g["contact"]),
            attendance_so_far_pct=ratio(g["attended"], g["booked"]),
            paid_per_attended_so_far_pct=ratio(g["paid"], g["attended"]),
        )

    target = data["target"]
    if type(target) != int or target < 1:
        raise ValueError("Expected a positive target")
    gap = max(0, target - counts["paid"])
    if counts["attended"] >= 20 and not counts["paid"]:
        test = "Review five objections and decision dates before changing price."
    elif (
        groups["direct"]["contact"] >= 100
        and groups["direct"]["booked"] * 10 < groups["direct"]["contact"]
    ):
        test = (
            "Test a single opener on 20 comparable accounts. Measure unique bookings."
        )
    elif counts["offered"] > counts["paid"]:
        test = "Review pending offer outcomes and agree next decision dates where permitted."
    elif not counts["contact"]:
        test = "Review a small sample of buyers and partners. Prepare a fictional lead demo."
    else:
        test = "Check decision maker attendance and record one obstacle per lost deal."
    return dict(
        simulation=data.get("simulation", False),
        start=str(start),
        through=str(until),
        days_left=max(0, (end - today).days),
        cohort=summary(Counter(counts)),
        sources={s: summary(g) for s, g in groups.items()},
        recent_7_day_events=dict(events),
        activity_days_in_window=sum(d <= until for d in days),
        activity_totals=dict(activity),
        first_cash=cash,
        currency=data.get("currency", "UNIT"),
        target=target,
        paid_gap=gap,
        setup_pending_at_cutoff=counts["paid"] - counts["live"],
        due_as_of=on,
        due=sorted(due),
        checks=issues,
        experiment=test,
    )


def draft(result, model):
    if not re.fullmatch("[A-Za-z0-9._:-]+", model) or "cloud" in model.lower():
        raise ValueError("Select a local model")
    payload = json.dumps(
        dict(
            model=model,
            stream=False,
            messages=[
                dict(
                    role="system",
                    content="اكتب بالمصري اقتراح تجربة واحدة وخطوتين للتنفيذ وسؤال للمشتري عن سبب تأخر قرار الشراء. لا تخترع حقائق أو نتائج. لا ترسل شيئا. الحسابات من التقرير فقط.",
                ),
                dict(
                    role="user",
                    content=json.dumps(
                        {
                            k: result[k]
                            for k in ("simulation", "cohort", "paid_gap", "experiment")
                        }
                    ),
                ),
            ],
        )
    ).encode()
    req = Request(
        "http://127.0.0.1:11434/api/chat", payload, {"Content-Type": "application/json"}
    )
    with build_opener(ProxyHandler({})).open(req, timeout=120) as resp:
        return json.load(resp)["message"]["content"]


def write_new(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("plan", help="Model-specific practice calculator")
    s.add_argument("--case", choices=CASES, required=True)
    for name in ("target", "available", "capacity"):
        s.add_argument("--" + name, type=int)
    for name in ("rate1", "rate2", "price", "fee-pct"):
        s.add_argument("--" + name, type=float)
    s.add_argument(
        "--currency", default="USD", help="Label only, no exchange-rate conversion"
    )
    for name in ("demo", "init", "review"):
        q = sub.add_parser(name)
        if name != "demo":
            q.add_argument("file", type=Path)
        q.add_argument(
            "--on",
            default=datetime.now(timezone.utc).date().isoformat(),
            help="YYYY-MM-DD, UTC campaign day",
        )
        if name == "init":
            q.add_argument("--target", type=int, required=True)
            q.add_argument("--currency", default="UNIT")
        if name != "init":
            q.add_argument("--model", help="Optional local Ollama model name")
    a = p.parse_args()
    if a.cmd == "plan":
        out = plan(**{k: v for k, v in vars(a).items() if k != "cmd"})
    else:
        day(a.on)
        if a.cmd == "init":
            if a.target < 1 or not re.fullmatch("[A-Z]{3}|UNIT", a.currency):
                raise ValueError("Check target and currency")
            return write_new(a.file, empty(a.on, a.target, a.currency))
        data = (
            demo(a.on)
            if a.cmd == "demo"
            else json.loads(a.file.read_text(encoding="utf-8-sig"))
        )
        out = review(data, a.on)
    print(json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False))
    if getattr(a, "model", None):
        print("AI draft only / مسودة للمراجعة", draft(out, a.model))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
        sys.exit("Check input or local service: " + str(exc))
