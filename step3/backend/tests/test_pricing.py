import math

import pytest

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_ok():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_vanilla_call_known_value():
    payload = {
        "option_type": "call",
        "spot": 100,
        "strike": 100,
        "rate": 0.05,
        "dividend_yield": 0.0,
        "vol": 0.20,
        "time_to_expiry": 1.0,
        "quantity": 1,
    }
    r = client.post("/api/v1/pricing/vanilla", json=payload)
    assert r.status_code == 200
    data = r.json()

    # Reference value for this parameter set (Black–Scholes) ≈ 10.4506
    assert abs(data["price_per_unit"] - 10.4505836) < 1e-3
    assert abs(data["price_total"] - data["price_per_unit"]) < 1e-9

    g = data["greeks"]
    for k in ["delta", "gamma", "vega", "theta", "rho"]:
        assert k in g
        assert isinstance(g[k], (int, float))


def test_put_call_parity():
    base = {
        "spot": 125.0,
        "strike": 130.0,
        "rate": 0.03,
        "dividend_yield": 0.01,
        "vol": 0.25,
        "time_to_expiry": 0.75,
        "quantity": 1,
    }

    call = client.post("/api/v1/pricing/vanilla", json={**base, "option_type": "call"}).json()
    put = client.post("/api/v1/pricing/vanilla", json={**base, "option_type": "put"}).json()

    lhs = call["price_per_unit"] - put["price_per_unit"]
    rhs = base["spot"] * math.exp(-base["dividend_yield"] * base["time_to_expiry"]) - base["strike"] * math.exp(-base["rate"] * base["time_to_expiry"])

    assert abs(lhs - rhs) < 1e-6


def test_call_spread_matches_difference_of_calls():
    base = {
        "spot": 100.0,
        "rate": 0.04,
        "dividend_yield": 0.00,
        "vol": 0.22,
        "time_to_expiry": 0.75,
        "quantity": 1,
    }

    k1 = 95.0
    k2 = 110.0

    call1 = client.post(
        "/api/v1/pricing/vanilla",
        json={**base, "option_type": "call", "strike": k1},
    ).json()
    call2 = client.post(
        "/api/v1/pricing/vanilla",
        json={**base, "option_type": "call", "strike": k2},
    ).json()

    spread = client.post(
        "/api/v1/pricing/call-spread",
        json={
            **base,
            "strike_long": k1,
            "strike_short": k2,
        },
    )
    assert spread.status_code == 200
    data = spread.json()

    expected = call1["price_per_unit"] - call2["price_per_unit"]
    assert data["price_per_unit"] == pytest.approx(expected, rel=1e-12, abs=1e-12)


def test_call_spread_quantity_scales_total():
    payload = {
        "spot": 100.0,
        "strike_long": 95.0,
        "strike_short": 110.0,
        "rate": 0.04,
        "dividend_yield": 0.00,
        "vol": 0.22,
        "time_to_expiry": 0.75,
        "quantity": 12.5,
    }

    r = client.post("/api/v1/pricing/call-spread", json=payload)
    assert r.status_code == 200
    data = r.json()

    assert data["price_total"] == pytest.approx(data["price_per_unit"] * payload["quantity"], rel=1e-12, abs=1e-12)
