# PharmaGarde Agadir API

A small API that tells which pharmacy is on duty tonight in a district of Agadir (Morocco).
Final project of ESOF401 Software Deployment and Maintenance.

**Student:** Anas Abaouz - 20222022630

The idea comes from my ESOF201 requirements project. The pharmacies and phone numbers are
sample data, do not use them in real life.

## Tools

| Phase | Tool | Configuration |
|---|---|---|
| Packaging | Docker and Compose | `Dockerfile`, `docker-compose.yml` |
| Deployment (CI/CD) | GitHub Actions | `.github/workflows/ci.yml` |
| Monitoring | Prometheus and Grafana | `monitoring/prometheus/`, `monitoring/grafana/` |
| Logging (bonus) | Grafana Loki, with Alloy | `monitoring/loki/`, `monitoring/alloy/` |

## Run it

You need Docker with Compose. Python 3.12 is only needed for the traffic script and the tests.

```bash
cp .env.example .env          # then change GRAFANA_PASSWORD in .env
docker compose up -d --build --wait
```

| What | Address |
|---|---|
| API documentation | http://localhost:8000/docs |
| Health | http://localhost:8000/health |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (user `admin`, password from `.env`) |

The dashboard is in Grafana > Dashboards > **PharmaGarde Agadir**.

Stop everything with `docker compose down` (add `-v` to also delete the data).

## Endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/pharmacies?district=dakhla` | List of pharmacies, the filter is optional |
| GET | `/pharmacies/on-duty?district=dakhla` | Pharmacy on duty tonight (20:00-09:00) |
| POST | `/reports` | Report wrong information, `{"pharmacy_id": 4, "reason": "closed"}` |
| GET | `/health` | Status and version of the application |
| GET | `/metrics` | Metrics for Prometheus |

Districts: `talborjt`, `dakhla`, `hay-mohammadi`.

## See it working

1. In `.env`, set `ERROR_RATE=0.2` (20% of the duty requests fail), then run
   `docker compose up -d --wait api`.
2. Send traffic for two minutes: `python scripts/traffic.py 120`
3. Look at the dashboard, then at http://localhost:9090/alerts: `HighErrorRate` goes to
   *pending* and then *firing*.
4. In Grafana > Explore > Loki, search the logs:

```logql
{service="pharmagarde-api", level="error"}
{service="pharmagarde-api"} | json | status=503
```

## Tests

```bash
python -m venv .venv
.venv/Scripts/activate        # Linux and Mac: source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check .
pytest
```

## Pipeline

Every push to `main` or `develop` runs **build → test → package**. The package job builds the
image, starts it and calls `/health`. For a version tag like `v1.0.0` it also pushes the image
to the GitHub Container Registry.
