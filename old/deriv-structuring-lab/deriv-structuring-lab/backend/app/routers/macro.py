from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.macro.treasury import fetch_latest_yield_curve
from app.models import TreasuryYieldCurve
from app.schemas import TreasuryRefreshResponse, YieldCurve

router = APIRouter(prefix="/macro", tags=["macro"])


def _to_schema(m: TreasuryYieldCurve) -> YieldCurve:
    return YieldCurve(curve_date=m.curve_date, tenors=m.tenors, source=m.source)


@router.get("/treasury/yield-curve/latest", response_model=TreasuryRefreshResponse)
def latest_yield_curve(
    refresh: bool = Query(default=False),
    year: int | None = Query(default=None, ge=1990, le=2100),
    db: Session = Depends(get_db),
):
    """Return the latest cached curve. If refresh=true or cache is empty, fetch from Treasury."""
    stmt = select(TreasuryYieldCurve).order_by(desc(TreasuryYieldCurve.curve_date)).limit(1)
    cached = db.execute(stmt).scalars().first()

    if cached is not None and not refresh:
        return TreasuryRefreshResponse(status="cached", curve=_to_schema(cached))

    curve_date, tenors = fetch_latest_yield_curve(year=year)

    # Only insert if we don't have this date already.
    exists_stmt = select(TreasuryYieldCurve).where(TreasuryYieldCurve.curve_date == curve_date).limit(1)
    existing = db.execute(exists_stmt).scalars().first()

    if existing is None:
        row = TreasuryYieldCurve(curve_date=curve_date, tenors=tenors, source="treasury_xml")
        db.add(row)
        db.commit()
        db.refresh(row)
        return TreasuryRefreshResponse(status="refreshed", curve=_to_schema(row))

    return TreasuryRefreshResponse(status="refreshed", curve=_to_schema(existing))
