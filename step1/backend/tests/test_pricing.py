import math

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.black_scholes import price_vanilla


def test_black_scholes_call_price_known_value():
    # Widely-used reference case
    res = price_vanilla(
        spot=100.0,
        strike=100.0,
        rate=0.05,
        dividend_yield=0.0,
        volatility=0.2,
        time_to_maturity_years=1.0,
        option_type="call",
    )
    assert res.premium == pytest.approx(10.4506, abs=1e-3)
    # Delta should be around 0.6368
    assert res.greeks.delta == pytest.approx(0.6368, abs=1e-3)


def test_black_scholes_put_price_known_value():
    res = price_vanilla(
        spot=100.0,
        strike=100.0,
        rate=0.05,
        dividend_yield=0.0,
        volatility=0.2,
        time_to_maturity_years=1.0,
        option_type="put",
    )
    assert res.premium == pytest.approx(5.5735, abs=1e-3)
    # Put delta should be around -0.3632
    assert res.greeks.delta == pytest.approx(-0.3632, abs=1e-3)


def test_api_pricing_vanilla_endpoint():
    client = TestClient(app)

    payload = {
        "spot": 100,
        "strike": 100,
        "rate": 0.05,
        "dividend_yield": 0.0,
        "volatility": 0.2,
        "time_to_maturity_years": 1.0,
        "option_type": "call",
        "quantity": 2,
    }

    r = client.post("/api/v1/pricing/vanilla", json=payload)
    assert r.status_code == 200
    data = r.json()

    assert "run_id" in data and isinstance(data["run_id"], str)
    assert "created_at_utc" in data

    assert data["premium_per_unit"] == pytest.approx(10.4506, abs=1e-3)
    assert data["premium_total"] == pytest.approx(2 * 10.4506, abs=1e-3)
    assert set(data["greeks"].keys()) == {"delta", "gamma", "vega", "theta", "rho"}
