from __future__ import annotations

from app.pricing.black_scholes import BSResults, black_scholes


def call_spread(
    *,
    spot: float,
    long_strike: float,
    short_strike: float,
    maturity_days: int,
    r: float,
    q: float,
    vol: float,
) -> tuple[float, BSResults, BSResults]:
    """Long call at K1, short call at K2 (K2 > K1 typically)."""
    long_leg = black_scholes(
        option_type="call",
        spot=spot,
        strike=long_strike,
        maturity_days=maturity_days,
        r=r,
        q=q,
        vol=vol,
    )
    short_leg = black_scholes(
        option_type="call",
        spot=spot,
        strike=short_strike,
        maturity_days=maturity_days,
        r=r,
        q=q,
        vol=vol,
    )

    price = long_leg.price - short_leg.price
    return float(price), long_leg, short_leg
