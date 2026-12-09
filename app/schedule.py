"""The pharmacies of Agadir known by the application."""
import json
from pathlib import Path

PHARMACIES = json.loads(
    (Path(__file__).parent / "data" / "pharmacies.json").read_text(encoding="utf-8")
)
DISTRICTS = sorted({p["district"] for p in PHARMACIES})
