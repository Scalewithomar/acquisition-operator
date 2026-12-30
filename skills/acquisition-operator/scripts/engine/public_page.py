"""Read one nominated public business page. No forms, cookies, auth or link crawling."""

import re, ipaddress, ssl, socket, http.client
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, unquote
from concurrent.futures import ThreadPoolExecutor
from sources import page
from .core import require, now


class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []
        self.links = []
        self.forms = 0
        self.in_title = False
        self.title = ""

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "svg", "template", "noscript"):
            self.skip += 1
        if self.skip:
            return
        if tag == "title":
            self.in_title = True
        if tag == "form":
            self.forms += 1
        if tag == "a":
            link = dict(attrs).get("href") or ""
            if link.lower().startswith(("tel:", "mailto:", "https://wa.me/")):
                self.links.append(unquote(link.split("?")[0]))

    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg", "template", "noscript"):
            self.skip = max(0, self.skip - 1)
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if not self.skip:
            if self.in_title:
                self.title += data
            self.parts.append(data)


class PublicHTTPS(http.client.HTTPSConnection):
    def connect(self):
        answers = socket.getaddrinfo(self.host, 443, type=socket.SOCK_STREAM)
        for entry in answers:
            ip = ipaddress.ip_address(entry[4][0])
            require(ip.is_global and not ip.is_multicast, "Nonpublic address")
        address = answers[0][4][0]
        raw = socket.create_connection((address, 443), timeout=self.timeout)
        self.sock = self._context.wrap_socket(raw, server_hostname=self.host)


def load_html(url):
    for _ in range(4):
        url = page(url)
        u = urlsplit(url)
        conn = PublicHTTPS(
            u.hostname, 443, timeout=9, context=ssl.create_default_context()
        )
        try:
            conn.request(
                "GET",
                u.path or "/",
                headers={
                    "User-Agent": "AcquisitionOperator/3.1 (public business contact review)",
                    "Accept": "text/html",
                },
            )
            resp = conn.getresponse()
            if resp.status in (301, 302, 303, 307, 308):
                nxt = urljoin(url, resp.getheader("Location", ""))
                require(
                    urlsplit(nxt).hostname.removeprefix("www.")
                    == u.hostname.removeprefix("www."),
                    "Redirect requires review",
                )
                url = nxt
                continue
            require(resp.status == 200, "HTTP " + str(resp.status))
            require(
                resp.headers.get_content_type()
                in ("text/html", "application/xhtml+xml"),
                "HTML required",
            )
            data = resp.read(2500001)
            require(len(data) <= 2500000, "Page too large")
            return url, data.decode(
                resp.headers.get_content_charset() or "utf8", errors="replace"
            )
        finally:
            conn.close()
    raise ValueError("Too many redirects")


def digits(s):
    return re.sub(
        r"[^0-9]",
        "",
        s.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")),
    )


def canonical(raw, row):
    n = digits(raw)
    if n.startswith("00"):
        return n[2:]
    prefix = digits(row.get("calling_code", ""))
    trunk = digits(row.get("trunk", ""))
    if prefix and trunk and n.startswith(trunk) and not str(raw).startswith("+"):
        return prefix + n[len(trunk) :]
    return n


def inspect(row, supplied=None):
    result = dict(
        id=row["id"],
        url=row["url"],
        date=now().date().isoformat(),
        status="unavailable",
        phone_match=False,
        email_match=False,
        forms=0,
        signals=[],
        links=[],
    )
    try:
        if supplied is None:
            url, html = load_html(row["url"])
        else:
            url = page(row["url"])
            require(
                page(supplied["url"]) == url
                and supplied["date"] == now().date().isoformat(),
                "Need matching current page",
            )
            require(
                40 <= len(supplied["text"]) <= 15000,
                "Use a short authorized source excerpt",
            )
            import html as markup

            html = markup.escape(supplied["text"])
        parser = Visible()
        parser.feed(html)
        visible = " ".join(" ".join(parser.parts).split())
        require(len(visible) > 40, "Too little visible content")
        require(
            not re.search(
                "just a moment|access denied|checking your browser|captcha verification|page not found",
                parser.title,
                re.I,
            ),
            "Page requires manual review",
        )
        phones = [
            canonical(v.split(":")[-1].split("/")[-1], row)
            for v in parser.links
            if v.lower().startswith(("tel:", "https://wa.me/"))
        ]
        nums = re.findall(r"(?<!\d)\+?\d(?:[\s().-]*\d){6,14}(?!\d)", visible)
        phones.extend(canonical(n, row) for n in nums)
        phone = canonical(row.get("phone", ""), row)
        email = row.get("email", "").strip().lower()
        matches = set(
            re.findall(
                r"[a-z0-9_.+%-]+@[a-z0-9.-]+\.[a-z]{2,}",
                visible.lower() + " " + " ".join(parser.links).lower(),
            )
        )
        hints = {
            "form": parser.forms > 0,
            "whatsapp": bool(
                re.search(r"whatsapp|واتس", visible, re.I)
                or any("wa.me/" in i for i in parser.links)
            ),
            "request": bool(
                re.search(
                    r"book (?:an?|your)|request (?:a|an)|احجز|طلب عرض|get a quote|حجز",
                    visible,
                    re.I,
                )
            ),
            "locations": bool(re.search(r"branches|locations|فروع", visible, re.I)),
            "purchase": bool(
                re.search(
                    r"checkout|add to cart|buy now|اشتر الآن|أضف للسلة", visible, re.I
                )
            ),
        }
        result.update(
            url=url,
            status="read",
            title=parser.title.strip()[:120],
            forms=parser.forms,
            phone_match=bool(len(phone) >= 7 and phone in phones),
            email_match=bool(email and email in matches),
            signals=[k for k, v in hints.items() if v],
            links=list(dict.fromkeys(v[:120] for v in parser.links))[:10],
        )
    except (
        OSError,
        ValueError,
        http.client.HTTPException,
        UnicodeError,
        LookupError,
        AttributeError,
    ) as e:
        result["reason"] = str(e)[:100]
    return result


def sourced(rows, pages):
    byid = {p["id"]: p for p in pages}
    require(
        len(byid) == len(pages) and set(byid) <= {r["id"] for r in rows},
        "Duplicate or orphan page",
    )
    return [inspect(row, byid[row["id"]]) for row in rows if row["id"] in byid]


def inspect_batch(rows):
    require(0 < len(rows) <= 50, "Review at most 50 authorized pages per batch")
    with ThreadPoolExecutor(max_workers=5) as pool:
        return list(pool.map(inspect, rows))
