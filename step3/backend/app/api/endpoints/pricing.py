from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException

from app.schemas.pricing import (
    CallSpreadPricingRequest,
    CallSpreadPricingResponse,
    Greeks,
    VanillaPricingRequest,
    VanillaPricingResponse,
)
from app.services.black_scholes import call_spread_price_and_greeks, price_and_greeks

router = APIRouter()


@router.post("/vanilla", response_model=VanillaPricingResponse)
def price_vanilla(req: VanillaPricingRequest) -> VanillaPricingResponse:
    try:
        res = price_and_greeks(
            option_type=req.option_type,
            spot=req.spot,
            strike=req.strike,
            rate=req.rate,
            dividend_yield=req.dividend_yield,
            vol=req.vol,
            time_to_expiry=req.time_to_expiry,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    run_id = str(uuid.uuid4())

    return VanillaPricingResponse(
        run_id=run_id,
        price_per_unit=res.price,
        price_total=res.price * req.quantity,
        greeks=Greeks(delta=res.delta, gamma=res.gamma, vega=res.vega, theta=res.theta, rho=res.rho),
    )


@router.post("/call-spread", response_model=CallSpreadPricingResponse)
def price_call_spread(req: CallSpreadPricingRequest) -> CallSpreadPricingResponse:
    try:
        res = call_spread_price_and_greeks(
            spot=req.spot,
            strike_long=req.strike_long,
            strike_short=req.strike_short,
            rate=req.rate,
            dividend_yield=req.dividend_yield,
            vol=req.vol,
            time_to_expiry=req.time_to_expiry,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    run_id = str(uuid.uuid4())
    return CallSpreadPricingResponse(
        run_id=run_id,
        price_per_unit=res.price,
        price_total=res.price * req.quantity,
        greeks=Greeks(delta=res.delta, gamma=res.gamma, vega=res.vega, theta=res.theta, rho=res.rho),
    )
