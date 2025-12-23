from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.db import Base


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    # e.g., "vanilla_option", "call_spread", "scenario_reprice"
    kind: Mapped[str] = mapped_column(String(64), index=True)

    input_payload: Mapped[dict] = mapped_column(JSON)
    output_payload: Mapped[dict] = mapped_column(JSON)


class TreasuryYieldCurve(Base):
    __tablename__ = "treasury_yield_curves"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    curve_date: Mapped[date] = mapped_column(Date, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    # Example: {"1M": 5.25, "2M": 5.31, ...} (rates in percent)
    tenors: Mapped[dict] = mapped_column(JSON)

    source: Mapped[str] = mapped_column(String(128), default="treasury_xml")
