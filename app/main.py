"""PharmaGarde Agadir: find the pharmacy on duty tonight."""
from fastapi import FastAPI, HTTPException

from app import config, schedule

app = FastAPI(title="PharmaGarde Agadir API", version=config.APP_VERSION)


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
def pharmacy_on_duty(district: str):
    if district not in schedule.DISTRICTS:
        raise HTTPException(404, f"unknown district, use one of {schedule.DISTRICTS}")
    return schedule.on_duty(district)
