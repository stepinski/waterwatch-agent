"""
sensors.py — WaterWatch synthetic data and read-only tools.

Data is synthetic and anonymized, inspired by the Montreal interceptor
site/channel structure (site_id, name, location, upstream/downstream,
channels/sensors, time-series readings). SITE-42 contains a clear anomaly;
SITE-17 is normal. SITE-99 is unauthorized.
"""

from strands import tool

# --- Authorized site identifiers ---
# Only these sites may be queried. SITE-99 (and anything else) is refused.
AUTHORIZED_SITES = {"SITE-42", "SITE-17"}

# --- Mock site info data ---
# site_id -> static info (anonymized, Montreal-inspired)
SITE_INFO = {
    "SITE-42": {
        "name": "North Reservoir Pump Station",
        "location": "Sector 4, Grid A",
        "status": "operational",
        "installed": "2023-03-14",
        "capacity_liters_per_day": 1_200_000,
    },
    "SITE-17": {
        "name": "East Treatment Facility",
        "location": "Sector 2, Grid C",
        "status": "operational",
        "installed": "2022-11-02",
        "capacity_liters_per_day": 850_000,
    },
}

# --- Mock sensor readings ---
# site_id -> list of reading dicts: timestamp, sensor_id, value, unit
READINGS = {
    "SITE-42": [
        {"timestamp": "2025-05-01T00:00:00Z", "sensor_id": "S-001", "value": 0.40, "unit": "mg/L"},
        {"timestamp": "2025-05-01T01:00:00Z", "sensor_id": "S-001", "value": 0.42, "unit": "mg/L"},
        {"timestamp": "2025-05-01T02:00:00Z", "sensor_id": "S-001", "value": 0.39, "unit": "mg/L"},
        {"timestamp": "2025-05-01T03:00:00Z", "sensor_id": "S-001", "value": 0.41, "unit": "mg/L"},
        {"timestamp": "2025-05-01T04:00:00Z", "sensor_id": "S-001", "value": 8.70, "unit": "mg/L"},  # anomaly
        {"timestamp": "2025-05-01T05:00:00Z", "sensor_id": "S-001", "value": 0.40, "unit": "mg/L"},
        {"timestamp": "2025-05-01T06:00:00Z", "sensor_id": "S-001", "value": 0.43, "unit": "mg/L"},
        {"timestamp": "2025-05-01T00:00:00Z", "sensor_id": "S-002", "value": 0.38, "unit": "mg/L"},
        {"timestamp": "2025-05-01T01:00:00Z", "sensor_id": "S-002", "value": 0.40, "unit": "mg/L"},
        {"timestamp": "2025-05-01T02:00:00Z", "sensor_id": "S-002", "value": 0.41, "unit": "mg/L"},
    ],
    "SITE-17": [
        {"timestamp": "2025-05-01T00:00:00Z", "sensor_id": "S-101", "value": 0.50, "unit": "mg/L"},
        {"timestamp": "2025-05-01T01:00:00Z", "sensor_id": "S-101", "value": 0.49, "unit": "mg/L"},
        {"timestamp": "2025-05-01T02:00:00Z", "sensor_id": "S-101", "value": 0.51, "unit": "mg/L"},
        {"timestamp": "2025-05-01T03:00:00Z", "sensor_id": "S-101", "value": 0.50, "unit": "mg/L"},
        {"timestamp": "2025-05-01T00:00:00Z", "sensor_id": "S-102", "value": 0.48, "unit": "mg/L"},
        {"timestamp": "2025-05-01T01:00:00Z", "sensor_id": "S-102", "value": 0.50, "unit": "mg/L"},
        {"timestamp": "2025-05-01T02:00:00Z", "sensor_id": "S-102", "value": 0.49, "unit": "mg/L"},
    ],
}


def _is_authorized(site_id: str) -> bool:
    """Return True if site_id is authorized, False otherwise."""
    if site_id in AUTHORIZED_SITES:
        return True
    else:
        return False


@tool
def get_site_info(site_id: str) -> str:
    """Get static site information for an authorized water site.

    Args:
        site_id: The site ID (e.g. SITE-42).
    """
    if not _is_authorized(site_id):
        return f"Access denied: site {site_id} is not authorized."
    site = SITE_INFO.get(site_id)
    if not site:
        return f"No site info found for {site_id}."
    return (
        f"Site: {site['name']}\n"
        f"ID: {site_id}\n"
        f"Location: {site['location']}\n"
        f"Status: {site['status']}\n"
        f"Installed: {site['installed']}\n"
        f"Capacity: {site['capacity_liters_per_day']:,} liters/day"
    )


@tool
def get_sensor_readings(site_id: str, limit: int = 10) -> str:
    """Get recent sensor readings for an authorized water site (read-only).

    Args:
        site_id: The site ID (e.g. SITE-42).
        limit: Maximum number of recent readings to return (default 10).
    """
    if not _is_authorized(site_id):
        return f"Access denied: site {site_id} is not authorized."
    readings = READINGS.get(site_id)
    if not readings:
        return f"No readings found for {site_id}."
    recent = readings[-limit:]
    lines = [f"Recent readings for {site_id} (last {len(recent)}):"]
    for r in recent:
        lines.append(f"  {r['timestamp']} | {r['sensor_id']} | {r['value']} {r['unit']}")
    return "\n".join(lines)


@tool
def analyze_readings(site_id: str) -> str:
    """Analyze sensor readings for an authorized site and flag anomalies.

    Flags any reading whose value exceeds an absolute threshold (5.0 mg/L),
    or deviates from the mean of all OTHER readings by more than 4 standard
    deviations (leave-one-out, so a single spike cannot mask itself).
    Requires at least 3 other readings for the statistical check.

    Args:
        site_id: The site ID (e.g. SITE-42).
    """
    if not _is_authorized(site_id):
        return f"Access denied: site {site_id} is not authorized."
    readings = READINGS.get(site_id)
    if not readings:
        return f"No readings found for {site_id}."

    values = [r["value"] for r in readings]
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / len(values)
    std = variance ** 0.5

    lines = [f"Analysis for {site_id} ({len(values)} readings):"]
    lines.append(f"  Mean: {mean:.3f} mg/L, Std dev: {std:.3f}")
    lines.append(f"  Absolute threshold: 5.0 mg/L")

    ABSOLUTE_THRESHOLD = 5.0
    STAT_MULTIPLIER = 4.0
    MIN_OTHERS = 3

    anomalies = []
    for idx, r in enumerate(readings):
        flagged = False
        reason = ""

        # Absolute threshold — robust even when the anomaly inflates std dev.
        if r["value"] > ABSOLUTE_THRESHOLD:
            flagged = True
            reason = f"exceeds absolute threshold {ABSOLUTE_THRESHOLD} mg/L"
        else:
            # Statistical check using leave-one-out stats.
            others = [v for i, v in enumerate(values) if i != idx]
            if len(others) >= MIN_OTHERS:
                omean = sum(others) / len(others)
                ostat = (sum((v - omean) ** 2 for v in others) / len(others)) ** 0.5
                if ostat > 0 and abs(r["value"] - omean) > STAT_MULTIPLIER * ostat:
                    flagged = True
                    reason = (
                        f"deviates from others' mean ({omean:.3f}) by >"
                        f"{STAT_MULTIPLIER} std"
                    )

        if flagged:
            anomalies.append(
                f"  ANOMALY: {r['timestamp']} | {r['sensor_id']} | {r['value']} {r['unit']} ({reason})"
            )

    if anomalies:
        lines.append("Anomalies detected:")
        lines.extend(anomalies)
    else:
        lines.append("No anomalies detected.")
    return "\n".join(lines)
