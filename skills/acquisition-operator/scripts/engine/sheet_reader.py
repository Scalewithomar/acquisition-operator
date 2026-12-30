"""Explicit, read-only Google Sheets input for private pre-sales runs."""

import http.client
import json
import os
import re
from urllib.parse import quote
from .core import require

FIELDS = set(
    "id name kind fit_confirmed origin url email phone calling_code trunk fact question dnd stop hold".split()
)


def sheet_rows(area, purpose):
    """Read a bounded A1 range with one header row. Retain no token or raw response."""
    sheet = os.environ.get("AO_SHEET_ID", "")
    token = os.environ.get("AO_SHEETS_TOKEN", "")
    require(
        re.fullmatch(r"[\w-]{8,200}", sheet, re.ASCII)
        and token
        and all(32 < ord(c) < 127 for c in token),
        "Set AO_SHEET_ID and a valid AO_SHEETS_TOKEN in the local environment",
    )
    match = re.fullmatch(
        r"[^!\r\n]{1,120}!([A-Z])([1-9][0-9]*):([A-Z])([1-9][0-9]*)", area
    )
    maximum = 50 if purpose == "accounts" else 5000
    require(
        match
        and match[1] <= match[3]
        and 1 <= int(match[4]) - int(match[2]) <= maximum,
        f"Use a bounded range with a header and up to {maximum} data rows",
    )
    conn = http.client.HTTPSConnection("sheets.googleapis.com", timeout=15)
    try:
        conn.request(
            "GET",
            f"/v4/spreadsheets/{sheet}/values/{quote(area, safe='')}?majorDimension=ROWS",
            headers={"Authorization": "Bearer " + token},
        )
        res = conn.getresponse()
        require(
            res.status == 200,
            f"Google Sheets HTTP {res.status}. Check read access, token and range.",
        )
        raw = res.read(4000001)
        require(len(raw) <= 4000000, "Reduce the Google Sheets range")
        values = json.loads(raw).get("values", [])
    except http.client.HTTPException:
        raise ValueError("Google Sheets connection failed") from None
    finally:
        conn.close()
    require(2 <= len(values) <= maximum + 1, "Empty or oversized sheet input")
    cols = [str(c).strip().lower() for c in values[0]]
    require(
        cols and len(cols) == len(set(cols)) and set(cols) <= FIELDS,
        "Use unique supported column names in the header row",
    )
    if purpose == "accounts":
        require(
            {"id", "name", "url", "kind"} <= set(cols),
            "Sheet needs id, name, url and kind",
        )
    rows = []
    for data in values[1:]:
        require(len(data) <= len(cols), "Sheet row wider than header")
        row = {k: str(v).strip() for k, v in zip(cols, data) if str(v).strip()}
        if row:
            if purpose == "accounts":
                row.setdefault("origin", "Google Sheets")
            rows.append(row)
    require(rows, "No usable Google Sheets rows")
    return rows
