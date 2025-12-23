from __future__ import annotations

import datetime as dt
import uuid
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.black_scholes import price_vanilla

router = APIRouter(prefix="/api/v1", tags=["pricing"])


OptionType = Literal["call", "put"]


class VanillaOptionRequest(BaseModel):
    spot: float = Field(..., gt=0, description="Spot price S")
    strike: float = Field(..., gt=0, description="Strike price K")
    rate: float = Field(..., description="Continuously-compounded risk-free rate r (e.g. 0.05)")
    dividend_yield: float = Field(0.0, description="Continuous dividend yield q (e.g. 0.02)")
    volatility: float = Field(..., ge=0, description="Annualized volatility sigma (e.g. 0.2)")
    time_to_maturity_years: float = Field(..., ge=0, description="Time to maturity T in years")
    option_type: OptionType = Field(..., description="call | put")
    quantity: float = Field(1.0, gt=0, description="Units/notional multiplier")


class Greeks(BaseModel):
    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


class VanillaOptionResponse(BaseModel):
    run_id: str
    created_at_utc: str
    premium_per_unit: float
    premium_total: float
    greeks: Greeks
    notes: dict


@router.post("/pricing/vanilla", response_model=VanillaOptionResponse)
def price_vanilla_option(payload: VanillaOptionRequest) -> VanillaOptionResponse:
    result = price_vanilla(
        spot=payload.spot,
        strike=payload.strike,
        rate=payload.rate,
        dividend_yield=payload.dividend_yield,
        volatility=payload.volatility,
        time_to_maturity_years=payload.time_to_maturity_years,
        option_type=payload.option_type,
    )

    run_id = str(uuid.uuid4())
    created = dt.datetime.now(dt.timezone.utc).isoformat()

    premium_total = result.premium * payload.quantity

    return VanillaOptionResponse(
        run_id=run_id,
        created_at_utc=created,
        premium_per_unit=float(result.premium),
        premium_total=float(premium_total),
        greeks=Greeks(
            delta=float(result.greeks.delta),
            gamma=float(result.greeks.gamma),
            vega=float(result.greeks.vega),
            theta=float(result.greeks.theta),
            rho=float(result.greeks.rho),
        ),
        notes={
            "units": {
                "premium": "price per 1 unit",
                "vega": "per 1.0 change in volatility",
                "rho": "per 1.0 change in rate",
                "theta": "per 1 year",
            },
            "model": "black_scholes_european",
        },
    )
