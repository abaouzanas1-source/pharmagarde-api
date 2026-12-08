"""PharmaGarde Agadir: find the pharmacy on duty tonight."""
from fastapi import FastAPI

from app import config

app = FastAPI(title="PharmaGarde Agadir API", version=config.APP_VERSION)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "version": config.APP_VERSION,
        "student_id": config.STUDENT_ID,
    }
