"""Evidence-based prospect review and offline HighLevel preview. No network calls."""

import argparse, sys, re, itertools
from collections import defaultdict, Counter
from datetime import date
from sources import save, read, page, domain, today

MAX = {
    "fit": 20,
    "potential": 15,
    "marketing": 15,
    "funnel": 15,
    "tech": 10,
    "intent": 10,
    "access": 10,
    "quality": 5,
}
NAMES = {
    "fit": "تطابق الشريحة",
    "potential": "إمكانات النشاط",
    "marketing": "نشاط التسويق",
    "funnel": "فجوة الحجز",
    "tech": "فجوة تقنية",
    "intent": "اهتمام بالشراء",
    "access": "الوصول للإدارة",
    "quality": "جودة الدليل",
}
FLAGS = {
    "branches": ("potential", 7),
    "economics": ("potential", 8),
    "campaign": ("marketing", 10),
    "followup_gap": ("funnel", 15),
    "tech_gap": ("tech", 10),
    "interest": ("intent", 10),
    "decision_maker": ("access", 10),
}


def txt(x):
    if not isinstance(x, str):
        raise ValueError("Text field expected")
    return " ".join(x.split())


def code(x):
    if not isinstance(x, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", x):
        raise ValueError("Stable alphanumeric ID required")
    return x.upper()


def flag(x):
    if type(x) == bool:
        return x
    if isinstance(x, str) and x.strip().lower() in (
        "",
        "0",
        "1",
        "true",
        "false",
        "yes",
        "no",
    ):
        return x.strip().lower() in ("1", "true", "yes")
    raise ValueError("Check boolean flag")


def digits(x):
    return x.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))


def normalize_phone(x):
    v = digits(txt(x))
    if not re.fullmatch(r"[0-9+(). -]+", v):
        return ""
    s = re.sub("[(). -]", "", v)
    if s.startswith("00"):
        s = "+" + s[2:]
    if re.fullmatch("01[0125][0-9]{8}", s):
        s = "+2" + s
    if re.fullmatch("201[0125][0-9]{8}", s):
        s = "+" + s
    return s if re.fullmatch(r"\+201[0125][0-9]{8}", s) else ""


def normalize_email(x):
    s = txt(x).lower()
    return s if re.fullmatch(r"[a-z0-9_.+%-]+@[a-z0-9.-]+\.[a-z]{2,}", s) else ""


def channels(r):
    return normalize_phone(r.get("phone", "")), normalize_email(r.get("email", ""))


def keyname(x):
    return re.sub(r"[\W_]+", "", txt(x).casefold())


def identity(r):
    p, e = channels(r)
    return {
        k + ":" + v
        for k, v in [
            ("domain", domain(r["url"]) if r.get("url") else ""),
            ("phone", p),
            ("email", e),
            ("name", keyname(r.get("name", ""))),
        ]
        if v
    }


def fresh(s, on):
    d = date.fromisoformat(s)
    if d > on:
        raise ValueError("Evidence after review date")
    return (on - d).days <= 30


def mentions(s, p, e):
    s = digits(s)
    nums = re.findall(
        r"(?<!\d)(?:\+?2[. ()-]*)?0[. ()-]*1[. ()-]*[0125](?:[. ()-]*\d){8}(?!\d)", s
    )
    mails = re.findall(r"[a-z0-9_.+%-]+@[a-z0-9.-]+\.[a-z]{2,}", s.casefold())
    return bool(p and p in [normalize_phone(i) for i in nums]), bool(e and e in mails)


def indicators(s):
    # Text cues only. Never infer installed software, missed bookings or consent.
    tests = {
        "whatsapp": r"whats\s?app|wa\.me|واتس",
        "form": r"fill (?:in|out) the form|\[input[^\]]*\]|طلب موعد|نموذج حجز",
        "callback": r"reception will call|call me back|we.ll call you|سنتصل بك",
        "booking": r"book (?:a|an|your|on|at)\b|request (?:an )?appointment|احجز",
        "implants": r"implant|زراعة الأسنان",
        "ortho": r"orthodont|تقويم الأسنان",
        "portfolio": r"case stud|portfolio|سابقة أعمال|دراسة حالة",
    }
    return [k for k, r in tests.items() if re.search(r, s, re.I)]


def run(rows, evidence, on, crm=None, blocked=()):
    seeds = {}
    groups = defaultdict(list)
    duplicates = defaultdict(set)
    index = defaultdict(set)
    for r in rows:
        k = code(r["id"])
        if k in seeds:
            raise ValueError("Duplicate ID " + k)
        if r["kind"] not in ("center", "partner", "other") or not txt(r["name"]):
            raise ValueError("Check name or kind " + k)
        seeds[k] = r
        for token in identity(r):
            index[token].add(k)
    for token, ids in index.items():
        if len(ids) > 1:
            for k in ids:
                duplicates[k].add(token.split(":")[0])
    for v in evidence:
        k = code(v["id"])
        if k not in seeds:
            raise ValueError("Orphan evidence " + k)
        groups[k].append(v)
    prior = defaultdict(set)
    deny = set()
    blockids = set()
    for is_block, b in itertools.chain(
        ((True, x) for x in blocked), ((False, x) for x in (crm or []))
    ):
        if b.get("id") and is_block:
            blockids.add(code(b["id"]))
        tokens = identity(b)
        if not tokens and not (is_block and b.get("id")):
            raise ValueError("No usable identity for comparison")
        for token in tokens:
            if is_block or flag(b.get("dnd", False)) or flag(b.get("stop", False)):
                deny.add(token)
            if not is_block:
                prior[token].add(str(b.get("id") or "existing"))
    # A suppression on any duplicate should prevent all copies from being actioned.
    queue = [
        k
        for k, r in seeds.items()
        if flag(r.get("stop", False))
        or flag(r.get("dnd", False))
        or k in blockids
        or identity(r) & deny
    ]
    suppressed = set(queue)
    while queue:
        for ident in identity(seeds[queue.pop()]):
            for other in index[ident] - suppressed:
                suppressed.add(other)
                queue.append(other)
    result = []
    for k, r in seeds.items():
        p, e = channels(r)
        tokens = identity(r)
        reasons = []
        proofs = []
        hints = []
        matches = set()
        for t in tokens:
            matches.update(prior[t])
        stopped = k in suppressed
        if stopped:
            reasons.append("وقف التواصل")
        if duplicates[k]:
            reasons.append("تداخل داخل الدفعة • " + ", ".join(sorted(duplicates[k])))
        if matches:
            reasons.append("تعارض سجلات CRM" if len(matches) > 1 else "موجود في CRM")
        if flag(r.get("hold", False)):
            reasons.append("مراجعة يدوية مطلوبة")
        facts = txt(r.get("fact", ""))
        active = fresh(r["date"], on)
        if not active:
            reasons.append("معلومة أقدم من 30 يوم")
        if not facts:
            reasons.append("ناقص وصف موثق")
        phoneok = emailok = False
        for v in groups[k]:
            u = page(v["url"])
            provider = code(v["provider"]).lower()
            if not fresh(v["date"], on):
                continue
            if provider == "hunter":
                hints.extend([x for x in v.get("hints", []) if normalize_email(x)])
                continue
            if domain(u) != domain(r["url"]) or provider not in (
                "web",
                "parallel",
                "firecrawl",
                "official",
            ):
                continue
            content = txt(v.get("text", ""))[:100000]
            if len(re.sub(r"【[^】]*】", "", content)) < 50:
                continue
            ph, em = mentions(content, p, e)
            phoneok |= ph
            emailok |= em
            proofs.append(
                dict(
                    url=u,
                    date=v["date"],
                    via=provider,
                    phone=ph,
                    email=em,
                    cues=indicators(content),
                )
            )
        if not (p or e):
            reasons.append("خط مختصر أو وسيلة غير صالحة للاستيراد")
        elif (r.get("phone") and not phoneok) or (r.get("email") and not emailok):
            reasons.append("وسيلة غير مطابقة للمصدر")
        if not proofs:
            reasons.append("المصدر يحتاج إعادة فحص")
        if r["kind"] == "other" or r.get("country") != "EG":
            reasons.append("خارج الشريحة")
        # Each positive item must be dated, documented and reviewed by the operator.
        points = {f: 0 for f in MAX}
        unknown = set(FLAGS)
        verified = {}
        if active and facts and proofs and r.get("country") == "EG":
            points["fit"] = {"center": 20, "partner": 15, "other": 0}[r["kind"]]
            if flag(r.get("public_path", False)) and any(
                set(v["cues"])
                & {"booking", "form", "whatsapp", "callback", "portfolio"}
                for v in proofs
            ):
                points["marketing"] = 5
        if phoneok or emailok:
            points["quality"] = 5
        if r["kind"] == "partner":
            reasons.append("مسار شراكة مستقل")
        for field, o in (r.get("verified") or {}).items():
            if field not in FLAGS:
                raise ValueError("Unknown signal " + field)
            if not (txt(o["evidence"]) and txt(o["source"]) and fresh(o["date"], on)):
                continue
            if type(o["value"]) != bool:
                raise ValueError("Verified flags must be true/false")
            if field in (
                "interest",
                "followup_gap",
                "tech_gap",
                "decision_maker",
                "economics",
            ) and o.get("basis") not in ("first_party", "authorized_audit"):
                raise ValueError("Direct evidence needed for " + field)
            unknown.discard(field)
            verified[field] = o
            if o["value"]:
                name, n = FLAGS[field]
                points[name] += n
        if "economics" in verified and not verified["economics"]["value"]:
            reasons.append("جدوى غير مثبتة")
        if "interest" in verified and not verified["interest"]["value"]:
            reasons.append("لا يوجد اهتمام حاليا")
        if (
            "followup_gap" in verified
            and not verified["followup_gap"]["value"]
            and not points["tech"]
        ):
            reasons.append("لم تظهر فجوة متابعة")
        if "decision_maker" in verified and not verified["decision_maker"]["value"]:
            reasons.append("لم يتم الوصول لصاحب القرار")
        if not points["fit"]:
            reasons.append("ملاءمة غير مؤكدة")
        score = sum(points.values())
        confidence = (
            (25 if proofs and active and facts else 0)
            + (25 if phoneok or emailok else 0)
            + round(50 * len(verified) / len(FLAGS))
        )
        stage = (
            "blocked"
            if stopped
            else (
                "review"
                if reasons
                else (
                    "priority"
                    if score >= 70
                    and confidence >= 65
                    and points["access"]
                    and (points["funnel"] or points["tech"])
                    and points["intent"]
                    else "research"
                )
            )
        )
        if not reasons and stage == "research":
            reasons.append("مطلوب تأهيل تجاري")
        question = (
            ""
            if stopped
            else txt(r.get("question", ""))
            or "من آخر 20 استفسار لنفس الخدمة كام واحد حجز، ومين عليه المتابعة؟"
        )
        if r["kind"] == "partner" and not r.get("question") and not stopped:
            question = "هل فيه مركز مناسب لديمو مشترك بإذن الإدارة؟"
        offer = (
            "Referral discussion"
            if r["kind"] == "partner"
            else "Booking workflow demo" if r["kind"] == "center" else "review"
        )
        cues = sorted(set(c for v in proofs for c in v["cues"]))
        if stopped:
            next_step = "استبعاد من أي إجراء"
        elif duplicates[k] or matches:
            next_step = "راجع الهوية والسجل قبل أي إجراء"
        elif not phoneok and not emailok:
            next_step = "تحقق من وسيلة العمل الرسمية"
        elif flag(r.get("hold", False)):
            next_step = "راجع العلاقة مع الشريك قبل اختيار مدخل واحد"
        elif r["kind"] == "partner":
            next_step = "تأكد من وجود عميل مصري مناسب وموافقته على المقدمة"
        elif stage == "priority":
            next_step = "راجع مصدر التأهيل وجهز ديمو بعد الموافقة"
        elif reasons != ["مطلوب تأهيل تجاري"]:
            next_step = "راجع سبب التعليق قبل التواصل"
        else:
            next_step = "تأكد من مسؤول المتابعة ثم اختبر الفرضية بإذنه"
        fields = dict(
            ao_external_id=k,
            ao_score=score,
            ao_confidence=confidence,
            ao_source=page(r["url"]),
            ao_reviewed=on.isoformat(),
            ao_observation=facts,
            ao_question=question,
            ao_route=offer,
            ao_permission="unknown",
            ao_status=stage,
        )
        body = dict(
            companyName=txt(r["name"]),
            website=page(r["url"]),
            source="Acquisition Operator",
            tags=["research-only"],
            dnd=True,
        )
        if phoneok:
            body["phone"] = p
        if emailok:
            body["email"] = e
        result.append(
            dict(
                cues=cues,
                next_step=next_step,
                id=k,
                name=txt(r["name"]),
                kind=r["kind"],
                area=txt(r.get("area", "")),
                url=page(r["url"]),
                date=r["date"],
                fact=facts,
                question=question,
                phone=p if phoneok and not stopped else "",
                email=e if emailok and not stopped else "",
                published=bool(phoneok or emailok),
                proofs=proofs,
                verified=verified,
                unknown=sorted(unknown),
                hints=[] if stopped else sorted(set(hints)),
                points=points,
                score=score,
                tier=(
                    "pending"
                    if confidence < 65
                    else (
                        "A"
                        if score >= 85
                        else "B" if score >= 70 else "C" if score >= 50 else "D"
                    )
                ),
                confidence=confidence,
                stage=stage,
                reason=reasons,
                offer=offer,
                preview=(
                    None
                    if stage != "priority"
                    else dict(contact=body, logical_fields=fields)
                ),
            )
        )
    result.sort(
        key=lambda x: (
            ["priority", "research", "review", "blocked"].index(x["stage"]),
            -x["score"],
            -x["confidence"],
            x["id"],
        )
    )
    return dict(
        weights=MAX,
        mode="offline_preview_only",
        as_of=on.isoformat(),
        crm_checked=crm is not None and bool(crm),
        remote_writes=0,
        counts=dict(Counter(x["stage"] for x in result)),
        records=result,
    )


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("input")
    a.add_argument("output")
    a.add_argument("--evidence", nargs="+", required=True)
    a.add_argument("--crm")
    a.add_argument("--suppress")
    a.add_argument("--on", default=today())
    q = a.parse_args()
    r = run(
        read(q.input),
        list(itertools.chain.from_iterable(map(read, q.evidence))),
        date.fromisoformat(q.on),
        read(q.crm) if q.crm else None,
        read(q.suppress) if q.suppress else [],
    )
    save(q.output, r)
    print(
        r["mode"],
        r["counts"],
        "published channel matches",
        sum(x["published"] for x in r["records"]),
        "CRM snapshot",
        r["crm_checked"],
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        sys.exit("Audit check: " + str(e))
