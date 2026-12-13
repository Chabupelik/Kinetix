from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_and_ready() -> None:
    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "ok"

    res_ready = client.get("/ready")
    assert res_ready.status_code == 200
    assert res_ready.json()["data"]["status"] == "ready"


def test_presets_and_solve_endpoints() -> None:
    presets_resp = client.get("/api/presets")
    assert presets_resp.status_code == 200
    bundle = presets_resp.json()["data"]

    tr_res = client.post(
        "/api/solve/transportation", json=bundle["transportation"][0]["payload"]
    )
    assert tr_res.status_code == 200
    assert tr_res.json()["data"]["optimal_cost"]["exact"] == "450"

    tr_lp_res = client.post(
        "/api/solve/transportation-as-simplex",
        json=bundle["transportation"][0]["payload"],
    )
    assert tr_lp_res.status_code == 200
    assert tr_lp_res.json()["data"]["optimal_value"]["exact"] == "450"

    sx_res = client.post("/api/solve/simplex", json=bundle["simplex"][0]["payload"])
    assert sx_res.status_code == 200
    assert sx_res.json()["data"]["status"] == "unbounded"

    sx_tr_res = client.post("/api/solve/simplex", json=bundle["simplex"][1]["payload"])
    assert sx_tr_res.status_code == 200
    assert sx_tr_res.json()["data"]["optimal_value"]["exact"] == "450"

    gr_res = client.post("/api/solve/graphical", json=bundle["graphical"][0]["payload"])
    assert gr_res.status_code == 200
    assert gr_res.json()["data"]["status"] == "unbounded"

    q_res = client.post("/api/solve/queueing", json=bundle["queueing"][0]["payload"])
    assert q_res.status_code == 200
    assert q_res.json()["data"]["idle_probability"]["exact"] == "8/131"


def test_api_validation_error_envelope() -> None:
    res = client.post(
        "/api/solve/queueing",
        json={"channels": 1, "arrival_rate": 2, "queue_limit": 0},
    )
    assert res.status_code == 422
    body = res.json()
    assert body["status"] == "error"
    assert "T_обс" in body["message"]
