from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
import os

import httpx
from flask import Flask, jsonify, Response, request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from hivebox import __version__


SENSEBOX_BASE_URL = "https://api.opensensemap.org"
# Default senseBox IDs (can be overridden with env var HIVEBOX_SENSEBOX_IDS as CSV)
DEFAULT_BOX_IDS = [
    "5eba5fbad46fb8001b799786",
    "5c21ff8f919bf8001adf2488",
    "5ade1acf223bd80019a1011c",
]

app = Flask(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter('hivebox_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('hivebox_request_duration_seconds', 'Request duration')
TEMPERATURE_GAUGE = Histogram('hivebox_temperature_celsius', 'Temperature readings')


def get_temperature_status(temp_c: float) -> str:
    """Return status based on temperature range."""
    if temp_c < 10:
        return "Too Cold"
    elif temp_c <= 36:
        return "Good"
    else:
        return "Too Hot"


# @app.before_request
# def before_request():
#     """Track request metrics."""
#     REQUEST_COUNT.labels(method=request.method, endpoint=request.endpoint).inc()


@app.route("/version")
def get_version() -> Any:
    """Return application version."""
    return jsonify({"version": __version__})


@app.route("/metrics")
def get_metrics() -> Response:
    """Return Prometheus metrics."""
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.route("/temperature")
def get_temperature() -> Any:
    """Return average temperature in °C across configured senseBoxes.

    Strategy: For each box id, fetch `/boxes/{id}` and look for the first
    sensor whose title or unit suggests temperature and has a `lastMeasurement`.
    Accept measurements not older than 1 hour.
    """
    with REQUEST_DURATION.time():
        now = datetime.now(timezone.utc)
        since = now - timedelta(hours=1)

        env_ids = os.getenv("HIVEBOX_SENSEBOX_IDS", "")
        box_ids = [s.strip() for s in env_ids.split(",") if s.strip()] or DEFAULT_BOX_IDS

        def parse_temp_from_box(box: Dict[str, Any]) -> Optional[float]:
            sensors: List[Dict[str, Any]] = box.get("sensors", [])
            for s in sensors:
                title = str(s.get("title", "")).lower()
                unit = str(s.get("unit", "")).lower()
                if "temp" not in title and unit not in ("c", "°c", "degc"):
                    continue
                last = s.get("lastMeasurement") or {}
                value = last.get("value")
                created_at = last.get("createdAt") or last.get("createdAtDate")
                if value is None or created_at is None:
                    continue
                try:
                    dt = datetime.fromisoformat(str(created_at).replace("Z", "+00:00"))
                    if dt < since:
                        continue
                    return float(value)
                except Exception:
                    continue
            return None

        values: List[float] = []
        try:
            with httpx.Client(base_url=SENSEBOX_BASE_URL, timeout=10.0) as client:
                for box_id in box_ids:
                    resp = client.get(f"/boxes/{box_id}")
                    if resp.status_code != 200:
                        continue
                    box = resp.json()
                    temp_val = parse_temp_from_box(box)
                    if temp_val is not None:
                        values.append(temp_val)
                        TEMPERATURE_GAUGE.observe(temp_val)
        except httpx.HTTPError as exc:
            return jsonify({"error": f"Failed to query openSenseMap: {exc}"}), 502

        if not values:
            return jsonify({"error": "No temperature values within last hour from configured boxes"}), 404

        avg = sum(values) / float(len(values))
        status = get_temperature_status(avg)
        
        return jsonify({
            "average_temperature_c": round(avg, 2),
            "status": status,
            "boxes_considered": len(values)
        })


