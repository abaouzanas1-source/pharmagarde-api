"""PharmaGarde Agadir: find the pharmacy on duty tonight."""
import time
import uuid
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel

from app import config, logs, metrics, schedule

log = logs.setup()
app = FastAPI(title="PharmaGarde Agadir API", version=config.APP_VERSION)


class Report(BaseModel):
    pharmacy_id: int
    reason: Literal["closed", "wrong_phone", "wrong_address"]


@app.middleware("http")
async def observe(request: Request, call_next):
    """Count, time and log every request."""
    request_id = request.state.request_id = uuid.uuid4().hex[:12]
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("unexpected error", extra={"fields": {"request_id": request_id}})
        response = JSONResponse({"detail": "internal error"}, status_code=500)
    seconds = time.perf_counter() - start

    # The route template keeps the number of label values small.
    route = request.scope.get("route")
    path = route.path if route else "unknown"
    response.headers["X-Request-ID"] = request_id
    if path in ("/metrics", "/health"):
        return response  # called every few seconds by the tools, not by users

    status = response.status_code
    metrics.REQUESTS.labels(request.method, path, status).inc()
    metrics.DURATION.labels(path).observe(seconds)
    write = log.error if status >= 500 else log.warning if status >= 400 else log.info
    write(
        "request finished",
        extra={
            "fields": {
                "request_id": request_id,
                "method": request.method,
                "path": path,
                "status": status,
                "duration_ms": round(seconds * 1000, 1),
            }
        },
    )
    return response


@app.get("/health")
def health():
    return {
        "status": "ok",
        "version": config.APP_VERSION,
        "pharmacies": len(schedule.PHARMACIES),
        "student_id": config.STUDENT_ID,
    }


@app.get("/pharmacies")
def list_pharmacies(district: str | None = None):
    if district and district not in schedule.DISTRICTS:
        raise HTTPException(404, f"unknown district, use one of {schedule.DISTRICTS}")
    return [p for p in schedule.PHARMACIES if district in (None, p["district"])]


@app.get("/pharmacies/on-duty")
def pharmacy_on_duty(district: str, request: Request):
    if district not in schedule.DISTRICTS:
        raise HTTPException(404, f"unknown district, use one of {schedule.DISTRICTS}")
    try:
        return schedule.on_duty(district)
    except schedule.ScheduleUnavailable as error:
        # Same request_id as the "request finished" log, to find both together.
        fields = {"request_id": request.state.request_id, "district": district}
        log.error(str(error), extra={"fields": fields})
        raise HTTPException(503, "duty schedule unavailable, try again") from error


@app.post("/reports", status_code=201)
def report_wrong_information(report: Report):
    if report.pharmacy_id not in {p["id"] for p in schedule.PHARMACIES}:
        raise HTTPException(404, "unknown pharmacy")
    metrics.REPORTS.labels(report.reason).inc()
    log.warning(
        "wrong information reported",
        extra={"fields": {"pharmacy_id": report.pharmacy_id, "reason": report.reason}},
    )
    return {"pharmacy_id": report.pharmacy_id, "status": "being checked"}


@app.get("/metrics", include_in_schema=False)
def prometheus_metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
