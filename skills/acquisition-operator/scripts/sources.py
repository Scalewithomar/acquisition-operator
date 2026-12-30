"""Optional public source adapters. Python 3.9+. Never writes to CRM or sends outreach."""

import argparse, csv, json, os, re, sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from zoneinfo import ZoneInfo
from datetime import datetime


def today():
    return datetime.now(ZoneInfo("Africa/Cairo")).date().isoformat()


def page(url):
    if not isinstance(url, str) or re.search(r'[\s\\<>"]', url):
        raise ValueError("Use a public HTTPS URL")
    u = urlsplit(url)
    h = (u.hostname or "").lower().rstrip(".")
    if (
        u.scheme != "https"
        or u.username is not None
        or u.port not in (None, 443)
        or not re.fullmatch(r"[a-z0-9][a-z0-9.\-]*\.[a-z]{2,}", h)
        or ".." in h
        or h.endswith(
            (".local", ".internal", ".localhost", ".test", ".invalid", ".home", ".lan")
        )
    ):
        raise ValueError("Only named public HTTPS pages are allowed")
    return urlunsplit(("https", h, u.path or "/", "", ""))


def domain(url):
    return urlsplit(page(url)).hostname.removeprefix("www.")


def read(path):
    p = Path(path)
    with p.open(encoding="utf-8-sig", newline="") as f:
        if p.suffix.lower() == ".csv":
            rows = list(csv.DictReader(f))
        elif p.suffix.lower() in (".jsonl", ".ndjson"):
            rows = [json.loads(x) for x in f if x.strip()]
        else:
            x = json.load(f)
            rows = x if isinstance(x, list) else x.get("records", x.get("results"))
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError("Expected rows")
    return rows


def save(path, value):
    with Path(path).open("x", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def api(endpoint, key, header, payload=None):
    token = os.environ.get(key)
    if not token:
        raise ValueError("Missing environment setting " + key)
    h = {
        header: ("Bearer " if header == "Authorization" else "") + token,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    req = Request(
        endpoint, None if payload is None else json.dumps(payload).encode(), h
    )
    try:
        with build_opener(NoRedirect()).open(req, timeout=40) as f:
            data = f.read(4000001)
            if len(data) > 4000000:
                raise ValueError("Response too large")
            return json.loads(data)
    except HTTPError as e:
        raise ValueError("Provider HTTP " + str(e.code)) from None
    except (TimeoutError, URLError):
        raise ValueError("Provider unavailable") from None


def hits(items):
    out = []
    for x in items:
        try:
            u = page(x.get("url"))
        except ValueError:
            continue
        out.append(
            dict(
                candidate=x.get("title") or domain(u),
                url=u,
                provider="parallel",
                date=today(),
                hint=" ".join(x.get("excerpts") or [])[:350],
                state="verify identity before audit",
            )
        )
    return out


def enrich(rows, provider):
    out = []
    for x in rows:
        url = page(x["url"])
        evidence = dict(id=x["id"], url=url, date=today(), provider=provider)
        if provider == "firecrawl":
            r = api(
                "https://api.firecrawl.dev/v2/scrape",
                "FIRECRAWL_API_KEY",
                "Authorization",
                dict(url=url, formats=["markdown"], onlyMainContent=False),
            )
            data = r.get("data") or {}
            final = (data.get("metadata") or {}).get("url") or url
            if not r.get("success") or domain(final) != domain(url):
                raise ValueError("Invalid scrape or cross-domain redirect")
            evidence.update(url=page(final), text=data["markdown"][:60000])
        elif provider == "hunter":
            q = urlencode(dict(domain=domain(url), type="generic", limit=5))
            data = api(
                "https://api.hunter.io/v2/domain-search?" + q,
                "HUNTER_API_KEY",
                "X-API-KEY",
            )["data"]
            hints = [
                e["value"]
                for e in data.get("emails", [])
                if e.get("type") == "generic"
                and e.get("value", "").lower().endswith("@" + domain(url))
            ]
            evidence.update(
                hints=hints, text="", status="unverified supplier suggestion only"
            )
        else:
            raise ValueError("Unknown provider")
        out.append(evidence)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "source", choices=["parallel", "parallel-file", "firecrawl", "hunter"]
    )
    p.add_argument(
        "input", help="Public search query, saved Parallel JSON or curated records"
    )
    p.add_argument("output")
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--allow-billable", action="store_true")
    a = p.parse_args()
    if Path(a.output).exists():
        raise ValueError("Output exists")
    if not 1 <= a.limit <= 25:
        raise ValueError("Limit 1 to 25")
    if a.source != "parallel-file" and not a.allow_billable:
        raise ValueError(
            "Online adapters require a cost-approved run with --allow-billable"
        )
    if a.source == "parallel-file":
        out = hits(read(a.input))[: a.limit]
    elif a.source == "parallel":
        r = api(
            "https://api.parallel.ai/v1/search",
            "PARALLEL_API_KEY",
            "x-api-key",
            dict(objective=a.input, search_queries=[a.input], max_results=a.limit),
        )
        out = hits(r["results"])[: a.limit]
    else:
        out = enrich(read(a.input)[: a.limit], a.source)
    save(a.output, out)
    print(len(out), "rows. No CRM actions.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        sys.exit("Source check: " + str(e))
