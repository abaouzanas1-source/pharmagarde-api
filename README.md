# PharmaGarde Agadir API

A small API that tells which pharmacy is on duty tonight in a district of Agadir (Morocco).
Final project of ESOF401 Software Deployment and Maintenance.

**Student:** Anas Abaouz - 20222022630

The idea comes from my ESOF201 requirements project. The pharmacies and phone numbers are
sample data, do not use them in real life.

## Run it

```bash
cp .env.example .env
docker compose up -d --build --wait
```

The API documentation is on http://localhost:8000/docs

## Endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/pharmacies?district=dakhla` | List of pharmacies, the filter is optional |
| GET | `/pharmacies/on-duty?district=dakhla` | Pharmacy on duty tonight (20:00-09:00) |
| POST | `/reports` | Report wrong information, `{"pharmacy_id": 4, "reason": "closed"}` |
| GET | `/health` | Status and version of the application |

Districts: `talborjt`, `dakhla`, `hay-mohammadi`.

## Tests

```bash
python -m venv .venv
.venv/Scripts/activate        # Linux and Mac: source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check .
pytest
```
