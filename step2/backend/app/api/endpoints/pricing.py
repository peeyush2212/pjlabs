from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException

from app.schemas.pricing import VanillaPricingRequest, VanillaPricingResponse, Greeks
from app.services.black_scholes import price_and_greeks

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
