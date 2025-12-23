from __future__ import annotations

import datetime as dt
import re
import xml.etree.ElementTree as ET
from typing import Optional, Tuple

import requests

from app.core.config import settings


_NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "d": "http://schemas.microsoft.com/ado/2007/08/dataservices",
    "m": "http://schemas.microsoft.com/ado/2007/08/dataservices/metadata",
}


def _parse_date(value: str) -> dt.date:
    # Treasury often returns something like 2025-01-02T00:00:00
    return dt.date.fromisoformat(value[:10])


def _normalize_tenor(field_name: str) -> Optional[str]:
    """Convert Treasury XML field names into human-friendly tenors.

    Examples:
      BC_1MONTH -> 1M
      BC_1_5MONTH -> 1.5M
      BC_2YEAR -> 2Y
    """
    if not field_name.startswith("BC_"):
        return None

    # BC_1_5MONTH
    m = re.fullmatch(r"BC_(\d+)(?:_(\d+))?MONTH", field_name)
    if m:
        whole = int(m.group(1))
        frac = m.group(2)
        if frac:
            return f"{whole}.{frac}M"
        return f"{whole}M"

    # BC_10YEAR
    m = re.fullmatch(r"BC_(\d+)YEAR", field_name)
    if m:
        years = int(m.group(1))
        return f"{years}Y"

    return None


def fetch_latest_yield_curve(year: int | None = None) -> Tuple[dt.date, dict]:
    """Fetch the latest Daily Treasury Par Yield Curve (CMT) from Treasury XML feed.

    Returns (curve_date, tenors_dict) where tenors_dict maps tenor labels to rates in percent.
    """
    if year is None:
        year = dt.date.today().year

    params = {
        "data": "daily_treasury_yield_curve",
        "field_tdr_date_value": str(year),
    }

    r = requests.get(settings.TREASURY_XML_URL, params=params, timeout=30)
    r.raise_for_status()

    root = ET.fromstring(r.text)

    entries = root.findall("atom:entry", _NS)
    if not entries:
        raise RuntimeError("No <entry> elements returned by Treasury feed")

    latest_date: Optional[dt.date] = None
    latest_tenors: Optional[dict] = None

    for e in entries:
        props = e.find("atom:content/m:properties", _NS)
        if props is None:
            continue

        record: dict[str, str] = {}
        for child in list(props):
            # child.tag is like {namespace}NEW_DATE
            tag = child.tag.split("}")[-1]
            if child.text is None:
                continue
            record[tag] = child.text.strip()

        if "NEW_DATE" not in record:
            continue

        d = _parse_date(record["NEW_DATE"])

        tenors: dict[str, float] = {}
        for k, v in record.items():
            tenor = _normalize_tenor(k)
            if not tenor:
                continue
            try:
                tenors[tenor] = float(v)
            except ValueError:
                continue

        if not tenors:
            continue

        if latest_date is None or d > latest_date:
            latest_date = d
            latest_tenors = tenors

    if latest_date is None or latest_tenors is None:
        raise RuntimeError("Could not parse any yield curve records")

    return latest_date, latest_tenors
