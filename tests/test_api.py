import json
import logging
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app import config, logs, schedule
from app.main import app

client = TestClient(app)


def test_health_is_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_filter_pharmacies_by_district():
    pharmacies = client.get("/pharmacies", params={"district": "dakhla"}).json()
    assert len(pharmacies) == 2
    assert {p["district"] for p in pharmacies} == {"dakhla"}


@pytest.mark.parametrize("district", schedule.DISTRICTS)
def test_every_district_has_a_pharmacy_on_duty(district):
    response = client.get("/pharmacies/on-duty", params={"district": district})
    assert response.status_code == 200
    assert response.json()["district"] == district


def test_unknown_district_returns_404():
    response = client.get("/pharmacies/on-duty", params={"district": "paris"})
    assert response.status_code == 404


def test_shift_does_not_change_at_midnight():
    evening = schedule.on_duty("talborjt", datetime(2026, 12, 10, 22, 0))
    night = schedule.on_duty("talborjt", datetime(2026, 12, 11, 3, 0))
    next_day = schedule.on_duty("talborjt", datetime(2026, 12, 11, 9, 0))
    assert evening == night
    assert next_day["id"] != night["id"]


def test_schedule_failure_returns_503(monkeypatch):
    monkeypatch.setattr(config, "ERROR_RATE", 1.0)
    response = client.get("/pharmacies/on-duty", params={"district": "dakhla"})
    assert response.status_code == 503


def test_report_is_accepted_and_counted():
    body = {"pharmacy_id": 4, "reason": "closed"}
    assert client.post("/reports", json=body).status_code == 201
    assert 'pharmagarde_reports_total{reason="closed"}' in client.get("/metrics").text


def test_bad_report_is_refused():
    body = {"pharmacy_id": 4, "reason": "i do not like it"}
    assert client.post("/reports", json=body).status_code == 422
    body = {"pharmacy_id": 999, "reason": "closed"}
    assert client.post("/reports", json=body).status_code == 404


def test_requests_are_counted_by_status():
    client.get("/pharmacies")
    text = client.get("/metrics").text
    assert 'http_requests_total{method="GET",path="/pharmacies",status="200"}' in text


def test_logs_are_json():
    record = logging.LogRecord("x", logging.WARNING, "", 0, "hello", None, None)
    record.fields = {"status": 404}
    entry = json.loads(logs.JsonFormatter().format(record))
    assert (entry["level"], entry["message"], entry["status"]) == ("warning", "hello", 404)
