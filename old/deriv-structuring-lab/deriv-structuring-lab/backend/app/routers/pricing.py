from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Run
from app.pricing.black_scholes import black_scholes
from app.pricing.structures import call_spread
from app.schemas import (
    CallSpreadRequest,
    CallSpreadResponse,
    Greeks,
    RunCreatedResponse,
    RunRecord,
    ScenarioRepriceRequest,
    ScenarioRepriceResponse,
    VanillaOptionRequest,
    VanillaOptionResponse,
)

router = APIRouter(prefix="/pricing", tags=["pricing"])


def _to_vanilla_response(req: VanillaOptionRequest) -> VanillaOptionResponse:
    res = black_scholes(
        option_type=req.option_type,
        spot=req.spot,
        strike=req.strike,
        maturity_days=req.maturity_days,
        r=req.r,
        q=req.q,
        vol=req.vol,
    )
    return VanillaOptionResponse(
        price=res.price,
        greeks=Greeks(
            delta=res.delta,
            gamma=res.gamma,
            vega=res.vega,
            theta=res.theta,
            rho=res.rho,
        ),
        model="black_scholes",
    )


def _run_record(model: Run) -> RunRecord:
    return RunRecord(
        id=model.id,
        created_at=model.created_at,
        kind=model.kind,
        input_payload=model.input_payload,
        output_payload=model.output_payload,
    )


def _save_run(db: Session, kind: str, input_payload: dict, output_payload: dict) -> Run:
    r = Run(kind=kind, input_payload=input_payload, output_payload=output_payload)
    db.add(r)
    db.commit()
    db.refresh(r)
    return r


@router.post("/vanilla", response_model=RunCreatedResponse)
def price_vanilla(req: VanillaOptionRequest, db: Session = Depends(get_db)):
    out = _to_vanilla_response(req)

    run = _save_run(
        db,
        kind=req.kind,
        input_payload=req.model_dump(),
        output_payload=out.model_dump(),
    )
    return RunCreatedResponse(run=_run_record(run))


@router.post("/call-spread", response_model=RunCreatedResponse)
def price_call_spread(req: CallSpreadRequest, db: Session = Depends(get_db)):
    price, long_leg, short_leg = call_spread(
        spot=req.spot,
        long_strike=req.long_strike,
        short_strike=req.short_strike,
        maturity_days=req.maturity_days,
        r=req.r,
        q=req.q,
        vol=req.vol,
    )

    long_out = VanillaOptionResponse(
        price=long_leg.price,
        greeks=Greeks(
            delta=long_leg.delta,
            gamma=long_leg.gamma,
            vega=long_leg.vega,
            theta=long_leg.theta,
            rho=long_leg.rho,
        ),
    )
    short_out = VanillaOptionResponse(
        price=short_leg.price,
        greeks=Greeks(
            delta=short_leg.delta,
            gamma=short_leg.gamma,
            vega=short_leg.vega,
            theta=short_leg.theta,
            rho=short_leg.rho,
        ),
    )

    out = CallSpreadResponse(
        price=price,
        long_leg=long_out,
        short_leg=short_out,
    )

    run = _save_run(
        db,
        kind=req.kind,
        input_payload=req.model_dump(),
        output_payload=out.model_dump(),
    )
    return RunCreatedResponse(run=_run_record(run))


@router.post("/scenario/reprice", response_model=RunCreatedResponse)
def scenario_reprice(req: ScenarioRepriceRequest, db: Session = Depends(get_db)):
    base_out = _to_vanilla_response(req.base)

    shocked = req.base.model_copy(deep=True)
    shocked.spot = shocked.spot * (1.0 + req.scenario.spot_shift_pct / 100.0)
    shocked.r = shocked.r + (req.scenario.r_shift_bps / 10000.0)
    shocked.vol = shocked.vol * (1.0 + req.scenario.vol_shift_pct / 100.0)

    shocked_out = _to_vanilla_response(shocked)

    deltas = {
        "price": shocked_out.price - base_out.price,
        "delta": shocked_out.greeks.delta - base_out.greeks.delta,
        "gamma": shocked_out.greeks.gamma - base_out.greeks.gamma,
        "vega": shocked_out.greeks.vega - base_out.greeks.vega,
        "theta": shocked_out.greeks.theta - base_out.greeks.theta,
        "rho": shocked_out.greeks.rho - base_out.greeks.rho,
    }

    out = ScenarioRepriceResponse(base=base_out, shocked=shocked_out, deltas=deltas)

    run = _save_run(
        db,
        kind="scenario_reprice",
        input_payload=req.model_dump(),
        output_payload=out.model_dump(),
    )
    return RunCreatedResponse(run=_run_record(run))
