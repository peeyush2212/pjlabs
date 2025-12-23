from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

OptionType = Literal["call", "put"]


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_pdf(x: float) -> float:
    return (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * x * x)


@dataclass(frozen=True)
class BSResults:
    price: float
    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


def black_scholes(
    *,
    option_type: OptionType,
    spot: float,
    strike: float,
    maturity_days: int,
    r: float,
    q: float,
    vol: float,
    day_count: int = 365,
) -> BSResults:
    """Black–Scholes (with continuous dividend yield / foreign rate q).

    Inputs:
      - r, q, vol are decimals (0.05 = 5%).
      - maturity_days is integer days.

    Outputs:
      - theta is per-year (not per-day).
      - vega is per 1.0 change in vol (so ~0.01 vol change multiplies by 0.01).
    """
    if spot <= 0 or strike <= 0:
        raise ValueError("spot and strike must be positive")
    if maturity_days <= 0:
        raise ValueError("maturity_days must be positive")
    if vol <= 0:
        raise ValueError("vol must be positive")

    T = maturity_days / float(day_count)
    sqrtT = math.sqrt(T)
    df_r = math.exp(-r * T)
    df_q = math.exp(-q * T)

    d1 = (math.log(spot / strike) + (r - q + 0.5 * vol * vol) * T) / (vol * sqrtT)
    d2 = d1 - vol * sqrtT

    nd1 = _norm_cdf(d1)
    nd2 = _norm_cdf(d2)
    nmd1 = _norm_cdf(-d1)
    nmd2 = _norm_cdf(-d2)
    pdf_d1 = _norm_pdf(d1)

    if option_type == "call":
        price = spot * df_q * nd1 - strike * df_r * nd2
        delta = df_q * nd1
        theta = (
            -(spot * df_q * pdf_d1 * vol) / (2.0 * sqrtT)
            - r * strike * df_r * nd2
            + q * spot * df_q * nd1
        )
        rho = strike * T * df_r * nd2
    elif option_type == "put":
        price = strike * df_r * nmd2 - spot * df_q * nmd1
        delta = df_q * (nd1 - 1.0)
        theta = (
            -(spot * df_q * pdf_d1 * vol) / (2.0 * sqrtT)
            + r * strike * df_r * nmd2
            - q * spot * df_q * nmd1
        )
        rho = -strike * T * df_r * nmd2
    else:
        raise ValueError("option_type must be 'call' or 'put'")

    gamma = (df_q * pdf_d1) / (spot * vol * sqrtT)
    vega = spot * df_q * pdf_d1 * sqrtT

    return BSResults(
        price=float(price),
        delta=float(delta),
        gamma=float(gamma),
        vega=float(vega),
        theta=float(theta),
        rho=float(rho),
    )
