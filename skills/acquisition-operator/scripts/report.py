"""Render a private offline prospect report. No remote assets, CRM or telemetry."""

import argparse, json, html
from pathlib import Path
from sources import page
from audit import NAMES, MAX


def esc(x):
    return html.escape(str(x), quote=True)


ST = {
    "research": "استكمال التأهيل",
    "review": "مراجعة",
    "blocked": "وقف التواصل",
    "priority": "معاينة فقط",
}
CUES = {
    "whatsapp": "واتساب",
    "booking": "حجز",
    "form": "حقول إدخال",
    "callback": "اتصال للتأكيد أو الرجوع",
    "implants": "زراعة",
    "ortho": "تقويم",
    "portfolio": "أعمال سابقة",
}
V = {
    "branches": "الفروع",
    "economics": "الجدوى الاقتصادية",
    "campaign": "وجود حملة نشطة",
    "interest": "نية الشراء",
    "followup_gap": "فجوة المتابعة",
    "tech_gap": "فجوة تقنية",
    "decision_maker": "الوصول لصاحب القرار",
}


def link(url, title):
    return f'<a target="_blank" rel="noreferrer noopener" href="{esc(page(url))}">{esc(title)}</a>'


def card(r):
    stage = r["stage"]
    title = esc(r["name"])
    closed = stage == "blocked"
    kind = (
        "شريك"
        if r["kind"] == "partner"
        else "مركز" if r["kind"] == "center" else "أخرى"
    )
    state = "شريك محتمل" if r["kind"] == "partner" and stage == "review" else ST[stage]
    start = f"""<article data-group="{esc(r['kind'])}" data-stage="{esc(stage)}">
<div class="space"><small>{esc(r['id'])} &nbsp; / &nbsp; {kind}</small><em>{state}</em></div>
<h2 dir="auto">{title}</h2><p class="sub">{esc(r['area'])}</p>"""
    if closed:
        return start + "<p>السجل مستبعد. لا توجد مسودة أو معاينة.</p></article>"
    contact = (
        " · ".join(esc(v) for v in [r["phone"], r["email"]] if v) or "في انتظار التحقق"
    )
    points = "".join(
        f'<div class="pair"><span>{esc(NAMES[k])}</span><b dir="ltr">{esc(r["points"][k])} / {m}</b></div>'
        for k, m in MAX.items()
    )
    proof = "".join(
        "<li>"
        + link(i["url"], i["via"] + " · " + i["date"])
        + (" · تطابق وسيلة العمل" if i["phone"] or i["email"] else "")
        + "</li>"
        for i in r["proofs"]
    )
    cues = "، ".join(CUES[x] for x in r["cues"]) or "غير محسوم"
    unknown = "، ".join(V[x] for x in r["unknown"]) or "مفيش حقول ناقصة في النموذج"
    flags = "".join(
        "<li>"
        + esc(V[k])
        + " • "
        + ("نعم" if x["value"] else "لا")
        + " • "
        + esc(x["evidence"])
        + " · "
        + esc(x["source"])
        + "</li>"
        for k, x in r["verified"].items()
    )
    extra = esc(" · ".join(r["reason"]))
    if r["kind"] == "partner":
        topic = "هل الشريك عنده مركز مناسب في مصر يوافق على مقدمة؟"
    elif "callback" in r["cues"]:
        topic = "اختبر انتقال طلب الموعد لموظف التأكيد."
    elif "form" in r["cues"] and "whatsapp" in r["cues"]:
        topic = "راجع طريقة التعامل مع طلب من أكتر من قناة."
    elif "branches" in r["verified"] and r["verified"]["branches"]["value"]:
        topic = "اسأل عن إسناد الطلب للفرع ومتابعة نتيجته."
    else:
        topic = "راجع مصير الاستفسار بعد أول رد."
    cx = (
        "اسأل عن زمن تسليم التقارير للعميل ورضاه عن وضوح الحضور."
        if r["kind"] == "partner"
        else "اسأل عن وقت الرد الفعلي. لم نرسل طلب حجز تجريبيا."
    )
    revenue = (
        "اطلب عدد المقدمات الفعلية والتكلفة لكل مركز دفع."
        if r["kind"] == "partner"
        else "اطلب أعدادا مجمعة وهامش الحالة قبل تقدير أي عائد."
    )
    preview = (
        (
            '<details><summary>معاينة محلية فقط</summary><pre dir="ltr">'
            + esc(json.dumps(r["preview"], ensure_ascii=False, indent=2))
            + "</pre></details>"
        )
        if r.get("preview")
        else ""
    )
    return (
        start
        + f"""<div class="meter"><div>دليل الملاءمة <b>{esc(r['score'])}/100</b></div><div>تغطية المعلومات <b>{esc(r['confidence'])}%</b></div></div>
<p>{esc(r['fact'])} • {link(r['url'],'المصدر')}</p><div class="contact" dir="auto">{contact}</div>
<p class="sub">{extra}</p><strong>{esc(r['next_step'])}</strong>
<div class="ask"><small>سؤال للمراجعة</small><p>{esc(r['question'])}</p></div>
<details><summary>تفاصيل التدقيق والأدلة</summary>
<p><b>النشاط</b> • {kind}، {esc(r['area'])}.</p>
<p><b>التسويق</b> • الإشارات النصية في الصفحات المتاحة تشمل {esc(cues)}. ظهور كلمة لا يثبت تشغيل أداة.</p>
<p><b>مسار الحجز</b> • {topic}</p>
<p><b>التقنية</b> • راجع الربط وسجل المهام مع المسؤول بإذنه.</p>
<p><b>تجربة العميل</b> • {cx}</p>
<p><b>الإيراد</b> • {revenue}</p>
<p><b>البيع</b> • مسار مقترح للمناقشة <bdi>{esc(r['offer'])}</bdi>.</p>
<p><b>لسه محتاجين نعرف</b> • {esc(unknown)}.</p>
{points}<ul>{flags}{proof}</ul></details>{preview}</article>"""
    )


def render(x):
    rows = x["records"]
    if x["mode"] != "offline_preview_only" or x["remote_writes"] != 0:
        raise ValueError("Offline report required")
    counts = [
        (len(rows), "إجمالي الجهات"),
        (sum(r["published"] for r in rows), "وسيلة مطابقة"),
        (sum(r["stage"] == "research" for r in rows), "استكمال التأهيل"),
        (sum(r["preview"] is not None for r in rows), "جاهز للمعاينة"),
    ]
    stats = "".join(f"<div><b>{n}</b>{t}</div>" for n, t in counts)
    options = "".join(f'<option value="{k}">{v}</option>' for k, v in ST.items())
    body = "".join(card(r) for r in rows)
    check = (
        "اتعملت مقارنة بنسخة محلية محتاجة تحديث"
        if x["crm_checked"]
        else "مافيش نسخة CRM للمقارنة"
    )
    return (
        """<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Acquisition Operator | مراجعة المرشحين</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f5;color:#153638;font:16px/1.75 Tahoma,Arial,sans-serif}main,header>div{margin:auto;max-width:1110px;padding:19px}header{background:#103437;color:#f8f9f3}header>div{padding-block:26px}
small{color:#087466;font:700 12px/1.6 system-ui;letter-spacing:.4px}header small{color:#ace5bb}h1,h2,p{margin:4px 0 9px}h1{font-size:clamp(26px,4vw,37px)}h2{font:700 22px/1.4 system-ui;text-align:right}a,strong{color:#07665d}article,.guide{background:white;border-radius:16px;border:1px solid #dbe4e0;padding:18px;overflow-wrap:anywhere}#grid,.stats,.meter,nav{display:grid;gap:12px;grid-template-columns:1fr 1fr;align-items:start}.stats{grid-template-columns:repeat(4,1fr);gap:7px}.stats div{border-top:1px solid #688888;padding:8px 0 0;font-size:14px}.stats b{font:700 30px system-ui;display:block;color:#d3f599}.space,.pair{display:flex;align-items:center;justify-content:space-between;gap:8px}em{padding:3px 9px;background:#e3f2da;border-radius:30px;font-size:13px;font-style:normal}.sub{color:#557173;font-size:14px}.contact{font:bold 15px system-ui;text-align:right;margin:10px 0}.meter{background:#eef5f3;padding:9px;border-radius:10px;font-size:14px}.meter b{display:block;font:700 20px system-ui}.ask{border-right:3px solid #34866f;background:#f6f8f6;margin:12px 0;padding:10px 13px}.ask p{margin:0}summary{cursor:pointer;color:#0a615d;font-weight:700}details{border-top:1px solid #dde5de;padding:10px 0 0;margin-top:10px}.pair{border-bottom:1px solid #edf1ee;font-size:14px}nav{grid-template-columns:2fr 1fr 1fr;margin:15px 0 5px}input,select{font:inherit;min-width:0;width:100%;border-radius:9px;border:1px solid #c4d3d2;padding:8px;background:white;color:inherit}pre{white-space:pre-wrap;overflow-wrap:anywhere}ul{padding-inline-start:19px}
@media(max-width:700px){#grid{grid-template-columns:100%}.stats,nav{grid-template-columns:1fr 1fr}input{grid-column:1/-1}main{padding:12px}article{padding:15px}}@media print{nav{display:none}article{break-inside:avoid}}</style>
<header><div><small>ACQUISITION OPERATOR &nbsp; / &nbsp; V2 &nbsp; / &nbsp; """
        + esc(x["as_of"])
        + """</small><h1>مراجعة فرص البيع والشراكة</h1><div class="stats">"""
        + stats
        + """</div></div></header>
<main><div class="guide">مطابقة وسيلة عمل مع صفحة عامة لا تثبت إن الرقم شغال أو إن صاحبه وافق على التواصل. """
        + check
        + """. مفيش رفع أو إرسال.
<details><summary>إزاي تقرأ الأرقام؟</summary>الدرجة بتجمع الأدلة المتاحة. الغياب ما يثبتش إن الجهة ضعيفة. التغطية مؤشر لاكتمال البحث، مش احتمال شراء. الترتيب للمراجعة أولا، والشراكات منفصلة. المعاينة تحتاج 70 نقطة وتغطية 65% ودليل على اهتمام وفجوة ووصول لصاحب قرار، ومن غير تعارض. روابط المواقع ممكن تنقل لصفحات خارجية. النتائج مبنية على النص المتاح أو مقتطف البحث عند تعذر فتح الصفحة.</details></div>
<nav><input id="q" type="search" aria-label="بحث" placeholder="ابحث بالاسم أو المنطقة أو الكود"><select id="kind" aria-label="النوع"><option value="">كل الجهات</option><option value="center">المراكز</option><option value="partner">الشركاء</option></select><select id="stage" aria-label="المرحلة"><option value="">كل الحالات</option>"""
        + options
        + """</select></nav>
<p id="n" class="sub"></p><div id="grid">"""
        + body
        + """</div></main>
<script>
const el=x=>document.getElementById(x);function draw(){let n=0;document.querySelectorAll("article").forEach(a=>{a.hidden=!a.textContent.toLowerCase().includes(el('q').value.toLowerCase().trim())||['kind','stage'].some(s=>el(s).value&&el(s).value!==a.dataset[s==='kind'?'group':s]);if(!a.hidden)n++});el('n').textContent='عدد النتائج '+n}document.querySelectorAll('input,select').forEach(s=>s.oninput=draw);draw()
</script></html>"""
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("audit")
    p.add_argument("output")
    a = p.parse_args()
    out = render(json.loads(Path(a.audit).read_text(encoding="utf8")))
    with open(a.output, "x", encoding="utf8") as f:
        f.write(out)
