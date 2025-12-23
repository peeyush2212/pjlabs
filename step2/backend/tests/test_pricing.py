import math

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
