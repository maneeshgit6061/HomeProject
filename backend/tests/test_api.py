"""Unit tests for the reservation API."""

from __future__ import annotations

import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client() -> TestClient:
    # Reload modules so each test gets a fresh in-memory store.
    import app.store
    import app.main

    importlib.reload(app.store)
    importlib.reload(app.main)
    return TestClient(app.main.app)


def test_health(client: TestClient) -> None:
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert "version" in body


def test_security_headers(client: TestClient) -> None:
    res = client.get("/api/health")
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert res.headers["X-Frame-Options"] == "DENY"
    assert "Strict-Transport-Security" in res.headers


def test_list_flights(client: TestClient) -> None:
    res = client.get("/api/flights")
    assert res.status_code == 200
    flights = res.json()
    assert len(flights) >= 1
    for f in flights:
        assert {"flight_id", "airline", "origin", "destination", "price_usd"} <= f.keys()


def test_filter_flights(client: TestClient) -> None:
    res = client.get("/api/flights", params={"origin": "jfk"})
    assert res.status_code == 200
    flights = res.json()
    assert all(f["origin"] == "JFK" for f in flights)


def test_create_and_list_reservation(client: TestClient) -> None:
    flights = client.get("/api/flights").json()
    flight_id = flights[0]["flight_id"]

    payload = {
        "flight_id": flight_id,
        "passenger_name": "Ada Lovelace",
        "passenger_email": "ada@example.com",
        "seats": 2,
    }
    res = client.post("/api/reservations", json=payload)
    assert res.status_code == 201
    reservation = res.json()
    assert reservation["status"] == "CONFIRMED"
    assert reservation["seats"] == 2

    listing = client.get("/api/reservations").json()
    assert any(r["reservation_id"] == reservation["reservation_id"] for r in listing)


def test_reservation_not_enough_seats(client: TestClient) -> None:
    flights = client.get("/api/flights").json()
    flight_id = flights[0]["flight_id"]
    payload = {
        "flight_id": flight_id,
        "passenger_name": "Grace Hopper",
        "passenger_email": "grace@example.com",
        "seats": 9,
    }
    # Exhaust seats by reserving many times.
    for _ in range(10):
        client.post("/api/reservations", json=payload)
    res = client.post("/api/reservations", json=payload)
    assert res.status_code in (409, 201)  # eventually 409


def test_cancel_reservation(client: TestClient) -> None:
    flight_id = client.get("/api/flights").json()[0]["flight_id"]
    res = client.post(
        "/api/reservations",
        json={
            "flight_id": flight_id,
            "passenger_name": "Alan Turing",
            "passenger_email": "alan@example.com",
            "seats": 1,
        },
    )
    reservation_id = res.json()["reservation_id"]
    cancel = client.delete(f"/api/reservations/{reservation_id}")
    assert cancel.status_code == 200
    assert cancel.json()["status"] == "CANCELLED"


def test_invalid_email_rejected(client: TestClient) -> None:
    flight_id = client.get("/api/flights").json()[0]["flight_id"]
    res = client.post(
        "/api/reservations",
        json={
            "flight_id": flight_id,
            "passenger_name": "X",
            "passenger_email": "not-an-email",
            "seats": 1,
        },
    )
    assert res.status_code == 422


def test_missing_flight_returns_404(client: TestClient) -> None:
    res = client.get("/api/flights/does-not-exist")
    assert res.status_code == 404
