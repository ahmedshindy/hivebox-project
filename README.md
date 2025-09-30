# HiveBox (Phase 1/2 MVP)

A minimal scaffold for the HiveBox project that prints the application version and exits. This lays the groundwork for later API work, CI/CD, and infrastructure.

## Version

Semantic Versioning: `0.0.1`

## Local usage (no container)

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .

hivebox-version
# expected output: 0.0.1
```

## Container usage

```bash
docker build -t hivebox:0.0.1 .
docker run --rm hivebox:0.0.1
# expected output: 0.0.1
```

## Repository workflow

- Use PRs for all changes; don’t push to `main` directly.
- Track tasks on a Kanban board: Backlog → Selected → In Progress → In Review → Done.

## Run the API (Phase 3)

Local (venv):

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
flask --app hivebox.api:app run --host 0.0.0.0 --port 8000
```

Endpoints:

- `GET /version` → `{ "version": "0.0.1" }`
- `GET /temperature` → `{ "average_temperature_c": <float>, "status": "<Too Cold|Good|Too Hot>", "boxes_considered": <int> }`
- `GET /metrics` → Prometheus metrics (text/plain)

Temperature Status:
- **Too Cold**: < 10°C
- **Good**: 10-36°C  
- **Too Hot**: > 36°C

Configuration:
- Set `HIVEBOX_SENSEBOX_IDS` environment variable with comma-separated senseBox IDs
- Default IDs: `5eba5fbad46fb8001b799786,5c21ff8f919bf8001adf2488,5ade1acf223bd80019a1011c`

Docker (API):

```bash
docker build -t hivebox:api .
docker run --rm -p 8000:8000 \
  -e HIVEBOX_SENSEBOX_IDS="5eba5fbad46fb8001b799786,5c21ff8f919bf8001adf2488,5ade1acf223bd80019a1011c" \
  hivebox:api \
  gunicorn -w 2 -b 0.0.0.0:8000 'hivebox.api:app'
```

