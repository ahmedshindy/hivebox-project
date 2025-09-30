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

```

## Container usage

```bash
docker build -t hivebox:0.0.1 .
docker run --rm hivebox:0.0.1

```


## Run the API 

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


### Tests 
```
    curl http://localhost:8000/temperature
    curl http://localhost:8000/metrics
    curl http://localhost:8000/metrics
```


Credits :
https://devopsroadmap.io/projects/hivebox/