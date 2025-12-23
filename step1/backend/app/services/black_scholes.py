from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal, Tuple

OptionType = Literal["call", "put"]


def _norm_cdf(x: float) -> float:
    """Standard normal CDF using error function."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_pdf(x: float) -> float:
    """Standard normal PDF."""
    return (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * x * x)


@dataclass(frozen=True)
class BlackScholesGreeks:
    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


@dataclass(frozen=True)
class BlackScholesResult:
    premium: float
    greeks: BlackScholesGreeks


def price_vanilla(
    *,
    spot: float,
    strike: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    time_to_maturity_years: float,
    option_type: OptionType,
) -> BlackScholesResult:
    """Price a European vanilla option with the Black–Scholes model.

    Inputs
    - spot: current spot price (S)
    - strike: strike price (K)
    - rate: continuously-compounded risk-free rate (r), e.g. 0.05
    - dividend_yield: continuous dividend yield (q), e.g. 0.02
    - volatility: annualized volatility (sigma), e.g. 0.2
    - time_to_maturity_years: time to maturity in years (T), e.g. 0.5
    - option_type: "call" | "put"

    Outputs
    - premium: price per 1 unit notional
    - greeks: delta/gamma/vega/theta/rho

    Notes
    - Vega/Rho are returned per 1.0 change in vol/rate (not per 1%).
    - Theta is returned per 1 year.
    """

    S = float(spot)
    K = float(strike)
    r = float(rate)
    q = float(dividend_yield)
    sigma = float(volatility)
    T = float(time_to_maturity_years)

    if S <= 0.0 or K <= 0.0:
        raise ValueError("spot and strike must be positive")

    # Handle edge cases explicitly.
    if T <= 0.0:
        intrinsic = max(S - K, 0.0) if option_type == "call" else max(K - S, 0.0)
        greeks = BlackScholesGreeks(
            delta=1.0 if (option_type == "call" and S > K) else (-1.0 if (option_type == "put" and K > S) else 0.0),
            gamma=0.0,
            vega=0.0,
            theta=0.0,
            rho=0.0,
        )
        return BlackScholesResult(premium=intrinsic, greeks=greeks)

    if sigma <= 0.0:
        # Deterministic forward under risk-neutral drift.
        forward = S * math.exp((r - q) * T)
        payoff = max(forward - K, 0.0) if option_type == "call" else max(K - forward, 0.0)
        premium = math.exp(-r * T) * payoff
        greeks = BlackScholesGreeks(delta=0.0, gamma=0.0, vega=0.0, theta=0.0, rho=0.0)
        return BlackScholesResult(premium=premium, greeks=greeks)

    sqrtT = math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / (sigma * sqrtT)
    d2 = d1 - sigma * sqrtT

    Nd1 = _norm_cdf(d1)
    Nd2 = _norm_cdf(d2)
    Nmd1 = _norm_cdf(-d1)
    Nmd2 = _norm_cdf(-d2)
    nd1 = _norm_pdf(d1)

    disc_q = math.exp(-q * T)
    disc_r = math.exp(-r * T)

    if option_type == "call":
        premium = S * disc_q * Nd1 - K * disc_r * Nd2
        delta = disc_q * Nd1
        theta = (
            -(S * disc_q * nd1 * sigma) / (2.0 * sqrtT)
            - r * K * disc_r * Nd2
            + q * S * disc_q * Nd1
        )
        rho = K * T * disc_r * Nd2
    else:
        premium = K * disc_r * Nmd2 - S * disc_q * Nmd1
        delta = disc_q * (Nd1 - 1.0)
        theta = (
            -(S * disc_q * nd1 * sigma) / (2.0 * sqrtT)
            + r * K * disc_r * Nmd2
            - q * S * disc_q * Nmd1
        )
        rho = -K * T * disc_r * Nmd2

    gamma = disc_q * nd1 / (S * sigma * sqrtT)
    vega = S * disc_q * nd1 * sqrtT

    return BlackScholesResult(
        premium=premium,
        greeks=BlackScholesGreeks(delta=delta, gamma=gamma, vega=vega, theta=theta, rho=rho),
    )
