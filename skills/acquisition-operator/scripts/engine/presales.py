"""One pass from a business brief and host-sourced accounts to a private review queue."""

import csv, math, re, html
from collections import Counter
from pathlib import Path
from .core import now, read, write, require, text
from .public_page import canonical, inspect_batch, sourced
from sources import page, domain, read as records
from audit import flag


def select_project(path):
    p = Path(path).expanduser()
    if p.is_file():
        return p
    choices = [(p / "business.json"), *p.glob("*/business.json")]
    choices = [f for f in choices if f.is_file() and not f.is_symlink()]
    require(
        choices,
        "No business.json found. The host should build the brief from authorized project context first.",
    )
    return max(
        choices, key=lambda f: (read(f).get("priority", 0), f.stat().st_mtime, str(f))
    )


def forecast(b):
    rates = b["rates"]
    require(
        len(rates) == 3
        and all(type(v) in (float, int) and 0 < v <= 100 for v in rates),
        "Three rates required, in percent",
    )
    target = b["target"]
    require(type(target) == int and target > 0, "Positive paid target required")
    require(
        type(b["first_payment"]) in (int, float) and 0 <= b["first_payment"] <= 1e12,
        "Invalid first payment",
    )
    result = {}
    for name, mult in [("downside", 0.8), ("base", 1), ("upside", 1.2)]:
        invite, show, close = rates
        close = min(100, round(close * mult, 6))
        attended = math.ceil(target * 100 / close)
        scheduled = math.ceil(attended * 100 / show)
        result[name] = dict(
            reached_accounts=math.ceil(scheduled * 100 / invite),
            scheduled=scheduled,
            attended=attended,
            paid_goal=target,
            close_pct=close,
            conditional_first_cash=round(target * b["first_payment"], 2),
        )
    return result


def tokens(row):
    keys = []
    if row.get("url"):
        keys.append("domain:" + domain(row["url"]))
    if row.get("email"):
        keys.append("email:" + row["email"].strip().lower())
    if row.get("name"):
        keys.append("name:" + re.sub(r"[\W_]+", "", row["name"].casefold()))
    if row.get("phone"):
        p = canonical(row["phone"], row)
        require(
            7 <= len(p) <= 15,
            "Supply an international phone or use calling_code and trunk",
        )
        keys.append("phone:" + p)
    return set(keys)


def prepare(b, rows, proofs, crm=(), suppressed=()):
    require(
        all(
            text(b.get(k))
            for k in (
                "name",
                "offer",
                "buyer",
                "owner",
                "currency",
                "market",
                "success",
            )
        ),
        "Complete the business definition",
    )
    scenario = forecast(b)
    require(0 < len(rows) <= 50, "Use 1–50 organizations per batch")
    evidence = {r["id"]: r for r in proofs}
    ids = {r["id"] for r in rows}
    require(
        len(ids) == len(rows)
        and all(re.fullmatch("[A-Za-z0-9_-]{1,48}", s) for s in ids),
        "Duplicate or invalid organization ID",
    )
    require(
        len(proofs) == len(evidence) and set(evidence) <= ids,
        "Duplicate or unknown evidence ID",
    )
    if b.get("fictional"):
        for r in rows:
            require(
                domain(r["url"]).endswith(".example.org"),
                "Use reserved domains in examples",
            )
    known = set()
    denied = set()
    stops = set()
    if b.get("calling_code") and b.get("trunk"):
        for r in [*rows, *crm, *suppressed]:
            r.setdefault("calling_code", b["calling_code"])
            r.setdefault("trunk", b["trunk"])
    for entry in crm:
        t = tokens(entry)
        require(t, "No usable CRM identifier")
        known.update(t)
        if flag(entry.get("dnd", False)) or flag(entry.get("stop", False)):
            denied.update(t)
    for entry in suppressed:
        t = tokens(entry)
        require(t or entry.get("id"), "Unusable suppression entry")
        if entry.get("id"):
            stops.add(entry["id"])
        denied.update(t)
    counts = Counter(k for row in rows for k in tokens(row))
    for _ in rows:
        prior = len(denied)
        for row in rows:
            t = tokens(row)
            if (
                row["id"] in stops
                or flag(row.get("stop", False))
                or flag(row.get("dnd", False))
                or t & denied
            ):
                denied.update(t)
        if len(denied) == prior:
            break
    out = []
    for row in rows:
        k = row["id"]
        require(
            text(row["name"]) and row["kind"] in ("buyer", "partner"),
            "Check organization and kind",
        )
        e = evidence.get(k, {})
        keys = tokens(row)
        blocked = bool(keys & denied)
        reasons = []
        if blocked:
            reasons.append("suppressed")
        if keys & known:
            reasons.append("CRM")
        if any(counts[v] > 1 for v in keys):
            reasons.append("duplicate")
        if flag(row.get("hold", False)):
            reasons.append("manual")
        if not flag(row.get("fit_confirmed", False)):
            reasons.append("fit")
        ok = (
            e.get("status") == "read"
            and domain(e["url"]) == domain(row["url"])
            and e["date"] == now().date().isoformat()
        )
        if not ok:
            reasons.append("source")
        phone = (
            row.get("phone", "")
            if ok and e.get("phone_match") is True and not blocked
            else ""
        )
        email = (
            row.get("email", "")
            if ok and e.get("email_match") is True and not blocked
            else ""
        )
        if not phone and not email:
            reasons.append("channel")
        if not text(row.get("question")) or not text(row.get("fact")):
            reasons.append("context")
        stage = (
            "blocked"
            if blocked
            else "hold"
            if reasons
            else "partner"
            if row["kind"] == "partner"
            else "research"
        )
        signals = e.get("signals", []) if ok else []
        score = (
            (40 if ok else 0)
            + (30 if phone or email else 0)
            + min(20, len(signals) * 10)
            + (10 if flag(row.get("fit_confirmed", False)) else 0)
        )
        question = row.get("question", "") if not reasons else ""
        draft = ""
        if question:
            if b.get("language") == "ar":
                draft = (
                    f"أهلا بفريق {row['name']}. أنا {b['owner']} من {b['name']}. "
                    + (
                        question
                        if stage == "partner"
                        else f"عندي سؤال بخصوص متابعة الطلبات عندكم. {question} لو مناسب أشارككم مثال قصير على بيانات تجريبية؟"
                    )
                )
            else:
                draft = f"Hello {row['name']} team, I’m {b['owner']} from {b['name']}. {question} May I share a short example of {b['offer']}?"
        out.append(
            dict(
                id=k,
                name=row["name"],
                kind=row["kind"],
                origin=row.get("origin", "input"),
                stage=stage,
                review_points=score if not blocked else 0,
                hold=" / ".join(reasons),
                source=page(e["url"] if ok else row["url"]),
                source_note=e.get("reason", "") if not ok else "",
                checked=e.get("date", ""),
                page_read=ok,
                phone=phone,
                email=email,
                signals=", ".join(signals),
                observation=row.get("fact", ""),
                question=question,
                draft=draft,
                owner=b["owner"],
                next_step="suppress"
                if blocked
                else "resolve hold"
                if reasons
                else "verify buyer role and permission",
                outreach="not_sent",
            )
        )
    out.sort(
        key=lambda x: (
            ["research", "partner", "hold", "blocked"].index(x["stage"]),
            -x["review_points"],
            x["id"],
        )
    )
    totals = dict(
        reviewed=len(rows),
        pages_read=sum(r["page_read"] for r in out),
        matched_organizations=sum(bool(r["phone"] or r["email"]) for r in out),
        phone_matches=sum(bool(r["phone"]) for r in out),
        email_matches=sum(bool(r["email"]) for r in out),
        drafts=sum(bool(r["draft"]) for r in out),
        stages=dict(Counter(r["stage"] for r in out)),
        messages_sent=0,
        crm_writes=0,
    )
    return dict(
        brief=b,
        reviewed_at=now().isoformat(),
        actual=totals,
        assumptions=scenario,
        records=out,
    )


def safe_cell(v):
    if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + v
    return v


def save_bundle(dest, result):
    dest = Path(dest).expanduser().resolve()
    require(
        not any((d / ".git").exists() for d in (dest, *dest.parents)),
        "Save private results outside Git",
    )
    dest.mkdir(parents=True, mode=0o700, exist_ok=False)
    write(dest / "review.json", result)
    b = result["brief"]
    actions = []
    for row in result["records"]:
        if row["stage"] == "blocked":
            continue
        onhold = row["stage"] == "hold"
        actions.append(
            dict(
                account_id=row["id"],
                organization=row["name"],
                owner=row["owner"],
                role=b.get(
                    "partner_role" if row["kind"] == "partner" else "buyer_role",
                    "Confirm buyer role",
                ),
                task=row["next_step"],
                status="manual_review" if onhold else "check_CRM_and_permission",
                acceptance=row["hold"]
                if onhold
                else "Record owner, source, decision access and allowed channel before any approach",
                discovery_question=row["question"],
                automatic_send=False,
            )
        )
    write(dest / "tasks.json", actions)

    with (dest / "queue.csv").open("x", encoding="utf-8-sig", newline="") as f:
        rows = result["records"]
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        for r in rows:
            writer.writerow({k: safe_cell(v) for k, v in r.items()})
    write(dest / "report.html", report(result))
    return dict(
        project=result["brief"]["name"],
        actual=result["actual"],
        scenario=result["assumptions"]["base"],
        first_checks=[r["name"] for r in rows if r["stage"] == "research"][:3],
        folder=str(dest),
    )


def execute(project, output, live=False, sheet_range=None, crm_range=None):
    dest = Path(output).expanduser().resolve()
    require(
        not dest.exists()
        and not any((p / ".git").exists() for p in (dest, *dest.parents)),
        "Use a fresh private directory outside Git",
    )
    file = select_project(project)
    b = read(file)

    def local(key, default=None):
        path = b.get(key, default)
        if not path:
            return []
        f = (file.parent / path).resolve()
        require(f.parent == file.parent.resolve(), "Use adjacent private input files")
        return records(f)

    from .sheet_reader import sheet_rows

    require(
        not ((sheet_range or crm_range) and b.get("fictional")),
        "Use private, non-teaching briefs for Google Sheets",
    )
    rows = (
        sheet_rows(sheet_range, "accounts")
        if sheet_range
        else local("accounts", "accounts.json")
    )
    require(not live or not b.get("fictional", False), "Never fetch teaching URLs")
    crm = local("crm")
    if crm_range:
        crm.extend(sheet_rows(crm_range, "crm"))
    blocked = local("suppress")
    for r in rows:
        page(r["url"])
    for r in rows:
        if "calling_code" in b:
            r.setdefault("calling_code", b["calling_code"])
        if "trunk" in b:
            r.setdefault("trunk", b["trunk"])
    prepare(b, rows, [], crm, blocked)
    snapshots = sourced(rows, local("pages"))
    proofs = inspect_batch(rows) if live else []
    selected = {p["id"]: p for p in proofs}
    for proof in snapshots:
        prior = selected.get(proof["id"], {})
        if prior.get("status") != "read":
            selected[proof["id"]] = proof
    proofs = list(selected.values())
    for proof in proofs:
        if proof["status"] != "read":
            continue
        row = next(r for r in rows if r["id"] == proof["id"])
        if row.get("phone") or row.get("email"):
            continue
        # An unambiguous organization channel is a research hint, never permission.
        phones = {
            canonical(v.split(":")[-1].split("/")[-1], row)
            for v in proof["links"]
            if v.lower().startswith(("tel:", "https://wa.me/"))
        }
        phones = {n for n in phones if 7 <= len(n) <= 15}
        emails = {
            v[7:].strip().lower()
            for v in proof["links"]
            if v.lower().startswith("mailto:")
            and re.fullmatch(
                r"(info|sales|office|hello|contact|support)@[A-Za-z0-9.-]+[.][a-z]+",
                v[7:].strip(),
                re.I,
            )
        }
        if len(phones) == 1:
            n = phones.pop()
            row["phone"] = n
            proof["phone_match"] = True
        if len(emails) == 1:
            row["email"] = emails.pop()
            proof["email_match"] = True
    b["crm_snapshot"] = bool(crm)
    b["suppressions"] = bool(blocked)
    b["source_mode"] = ("public HTTPS" if live else "input only") + (
        " + supplied page excerpts" if snapshots else ""
    )
    if sheet_range or crm_range:
        b["source_mode"] += " + Google Sheets"
        b["sheets_ranges"] = {"accounts": sheet_range, "crm": crm_range}
    return save_bundle(output, prepare(b, rows, proofs, crm, blocked))


def report(result):
    b, t = result["brief"], result["actual"]

    def h(v):
        return html.escape(str(v), quote=True)

    ar = b.get("language") == "ar"

    def tr(en, arabic):
        return arabic if ar else en

    titles = [
        ("reviewed", "Accounts", "جهات للمراجعة"),
        ("pages_read", "Pages read", "صفحات اتقرت"),
        ("matched_organizations", "Channel match", "جهات بوسيلة مطابقة"),
        ("drafts", "Drafts", "مسودات غير مرسلة"),
    ]

    def hold_text(r):
        if not ar:
            return r["hold"]
        reasons = {
            "suppressed": "مستبعد من التواصل",
            "manual": "مراجعة يدوية مطلوبة",
            "source": "تعذر التحقق من الصفحة",
            "channel": "وسيلة التواصل محتاجة مراجعة",
            "fit": "الشريحة لسه مش مؤكدة",
            "context": "السياق ناقص",
            "duplicate": "تكرار محتمل",
            "CRM": "موجود في سجل العملاء",
        }
        return " · ".join(reasons.get(k, k) for k in r["hold"].split(" / "))

    cards = "".join(f"<div><b>{t[k]}</b>{tr(en, a)}</div>" for k, en, a in titles)
    steps = "".join(f"<li>{h(x)}</li>" for x in b.get("checks", []))
    labels = {
        "research": tr("Research", "بحث قبل التواصل"),
        "hold": tr("Hold", "مراجعة يدوية"),
        "partner": tr("Partner", "شريك محتمل"),
        "blocked": tr("Suppressed", "مستبعد"),
    }
    boxes = []
    for r in result["records"]:
        draft = (
            f"<details><summary>{tr('Draft only', 'مسودة للمراجعة')}</summary><p>{h(r['draft'])}</p></details>"
            if r["draft"]
            else ""
        )
        boxes.append(f"""<article data-stage="{r["stage"]}"><small>{h(r["id"])} · {labels[r["stage"]]} · {h(r["origin"])}</small>
<h3 dir="auto">{h(r["name"])}</h3><div dir="ltr">{h(r["phone"])} {h(r["email"])}</div><p>{h(r["observation"])}</p>
<strong>{h(r["question"] or hold_text(r))}</strong><div>{h(b.get("partner_role" if r["kind"] == "partner" else "buyer_role", ""))}</div>{draft}<p><a target="_blank" rel="noreferrer noopener" href="{h(r["source"])}">{tr("Source", "المصدر")}</a> · {h(r["checked"])} · {tr("Evidence", "دليل")} {r["review_points"]}/100</p></article>""")
    options = "".join(
        f'<option value="{k}">{v} ({t["stages"].get(k, 0)})</option>'
        for k, v in labels.items()
    )
    scenarios = "".join(
        f"<tr><td>{s['close_pct']}%</td><td>{s['reached_accounts']}</td><td>{s['scheduled']}</td><td>{s['attended']}</td><td>{s['paid_goal']}</td><td>{s['conditional_first_cash']:,.0f} {h(b['currency'])}</td></tr>"
        for s in result["assumptions"].values()
    )
    disclosure = (
        tr("Scenario only", "مثال افتراضي")
        if b.get("fictional")
        else tr("Research", "مراجعة أولية")
    )
    return f"""<!doctype html><html lang="{"ar" if ar else "en"}" dir="{"rtl" if ar else "ltr"}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(b["name"])} · Presales</title>
<style>*{{box-sizing:border-box}}body{{background:#f4f3ed;font:16px/1.7 system-ui;color:#183d39;margin:auto;max-width:1140px;padding:22px}}header{{background:#103834;color:white;padding:26px;border-radius:18px}}h1,h2,h3,p{{margin:6px 0}}.stats,#grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}.stats{{grid-template-columns:repeat(4,1fr);margin-top:18px}}.stats b{{display:block;font-size:32px;color:#d6f48c}}section,article{{background:#fff;border:1px solid #ddd;border-radius:14px;padding:18px;overflow-wrap:anywhere}}section{{margin:16px 0;overflow:auto}}table{{width:100%;white-space:nowrap}}th,td{{padding:6px;text-align:start;border-bottom:1px solid #ddd}}summary,a{{cursor:pointer;color:#026850}}details{{margin:12px 0;background:#eef6ee;padding:10px}}input,select{{padding:10px;font:inherit;max-width:100%;border:1px solid #aaa;border-radius:8px;margin:10px 0}}@media(max-width:700px){{.stats{{grid-template-columns:1fr 1fr}}#grid{{grid-template-columns:1fr}}body{{padding:10px}}}}</style>
<header><small>PRIVATE / PRE-SALES · {disclosure} · {h(result["reviewed_at"][:10])}</small><h1>{h(b["name"])} · {h(b["market"])}</h1><p>{h(b["offer"])} · {h(b["buyer"])}</p><div class="stats">{cards}</div></header>
<section><h2>{tr("What was checked", "نتيجة المراجعة")}</h2><p>{tr("Matched phones", "أرقام مطابقة")} {t["phone_matches"]} · {tr("Matched emails", "بريد مطابق")} {t["email_matches"]} · {tr("Sent", "تم إرسال")} 0 · CRM writes 0</p>
<p>{tr("Contact matches indicate publication only. Check suppression and permission before outreach.", "التطابق مع موقع الجهة بيثبت النشر فقط. راجع الموافقة وقائمة المنع وسجل التواصل قبل أي إجراء. درجة الدليل مش احتمال شراء.")}</p>
<p>{h(b.get("source_mode", ""))} · CRM {tr("checked", "اتراجع") if b.get("crm_snapshot") else tr("not checked", "غير متاح")} · {tr("Suppression list", "قائمة المنع")} {tr("checked", "اتراجعت") if b.get("suppressions") else tr("not checked", "غير متاحة")}</p><ul>{steps}</ul></section>
<section><h2>{tr("Planning scenario", "سيناريو تخطيطي")}</h2><p>{h(b["success"])} · {b["rates"][0]}% / {b["rates"][1]}% / {b["rates"][2]}% · {h(b["first_payment"])} {h(b["currency"])}</p>
<table><tr>{"".join("<th>" + x + "</th>" for x in (["الإغلاق", "وصول مطلوب", "حجز", "حضور", "هدف مدفوع", "تحصيل مشروط بالهدف"] if ar else ["Close", "Reach", "Scheduled", "Attended", "Paid goal", "Cash if achieved"]))}</tr>{scenarios}</table></section>
<h2>{tr("Review queue", "قائمة المراجعة")}</h2><input id="q" placeholder="{tr("Search", "ابحث باسم الجهة")}"> <select id="stage"><option value="">{tr("All", "الكل")}</option>{options}</select>
<div id="grid">{"".join(boxes)}</div><script>const q=document.getElementById('q'),s=document.getElementById('stage');q.oninput=s.onchange=()=>document.querySelectorAll('article').forEach(a=>a.hidden=!!((s.value&&s.value!==a.dataset.stage)||!a.textContent.toLowerCase().includes(q.value.toLowerCase())))</script></html>"""
