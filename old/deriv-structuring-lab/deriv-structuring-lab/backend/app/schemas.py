from __future__ import annotations

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


OptionType = Literal["call", "put"]


class VanillaOptionRequest(BaseModel):
    kind: Literal["vanilla_option"] = "vanilla_option"

    option_type: OptionType = Field(description="call or put")
    spot: float = Field(gt=0, description="Current spot price")
    strike: float = Field(gt=0, description="Option strike")
    maturity_days: int = Field(gt=0, le=3650, description="Time to maturity in days")

    # Continuously compounded rates as decimals (e.g., 0.05 = 5%)
    r: float = Field(description="Risk-free rate")
    q: float = Field(default=0.0, description="Continuous dividend yield / foreign rate")

    vol: float = Field(gt=0, le=5.0, description="Volatility (decimal, e.g., 0.2)")


class Greeks(BaseModel):
    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


class VanillaOptionResponse(BaseModel):
    price: float
    greeks: Greeks
    model: str = "black_scholes"


class CallSpreadRequest(BaseModel):
    kind: Literal["call_spread"] = "call_spread"

    spot: float = Field(gt=0)
    maturity_days: int = Field(gt=0, le=3650)
    r: float
    q: float = 0.0
    vol: float = Field(gt=0, le=5.0)

    long_strike: float = Field(gt=0, description="Lower strike (long call)")
    short_strike: float = Field(gt=0, description="Upper strike (short call)")


class CallSpreadResponse(BaseModel):
    price: float
    long_leg: VanillaOptionResponse
    short_leg: VanillaOptionResponse


class ScenarioSpec(BaseModel):
    # shifts are additive in absolute terms (e.g., +0.01 means +1% in rate)
    spot_shift_pct: float = Field(default=0.0, description="Spot shock in percent, e.g. -5 means -5%")
    r_shift_bps: float = Field(default=0.0, description="Rate shock in basis points")
    vol_shift_pct: float = Field(default=0.0, description="Vol shock in percent, e.g. +10 means +10%")


class ScenarioRepriceRequest(BaseModel):
    base: VanillaOptionRequest
    scenario: ScenarioSpec


class ScenarioRepriceResponse(BaseModel):
    base: VanillaOptionResponse
    shocked: VanillaOptionResponse
    deltas: dict


class RunRecord(BaseModel):
    id: str
    created_at: datetime
    kind: str
    input_payload: dict
    output_payload: dict


class RunCreatedResponse(BaseModel):
    run: RunRecord


class YieldCurve(BaseModel):
    curve_date: date
    tenors: dict
    source: str


class TreasuryRefreshResponse(BaseModel):
    status: str
    curve: Optional[YieldCurve] = None
