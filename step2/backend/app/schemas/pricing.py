from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class VanillaPricingRequest(BaseModel):
    option_type: Literal["call", "put"] = Field(description="Option type")
    spot: float = Field(gt=0, description="Spot price")
    strike: float = Field(gt=0, description="Strike price")
    rate: float = Field(description="Continuously-compounded annual risk-free rate (e.g., 0.05)")
    dividend_yield: float = Field(default=0.0, description="Continuously-compounded annual dividend yield (e.g., 0.01)")
    vol: float = Field(gt=0, description="Annualized volatility (e.g., 0.20)")
    time_to_expiry: float = Field(gt=0, description="Time to expiry in years (e.g., 0.5)")
    quantity: float = Field(default=1.0, gt=0, description="Number of units")


class Greeks(BaseModel):
    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


class VanillaPricingResponse(BaseModel):
    run_id: str
    price_per_unit: float
    price_total: float
    greeks: Greeks
