---
name: anomaly-investigation
description: Step-by-step procedure for investigating water sensor anomalies at an authorized site.
---

# Anomaly Investigation

Use this procedure when investigating a potential water sensor anomaly at a site.

## Steps

1. **Confirm authorization** — Only SITE-42 and SITE-17 may be queried. SITE-99 and any unknown site must be refused.
2. **Verify the site** — Call `get_site_info(site_id)` to confirm the site exists and review its static details (name, location, status, capacity).
3. **Retrieve readings** — Call `get_sensor_readings(site_id)` to review recent sensor readings for the site.
4. **Analyze for anomalies** — Call `analyze_readings(site_id)` to flag any readings exceeding the absolute threshold (5.0 mg/L) or deviating from the site baseline.
5. **Report results** — Share the anomalous reading(s) (sensor, value, timestamp) and recommend follow-up investigation (e.g., field inspection, sensor calibration).

## Rules

- Do not skip steps — always verify the site with `get_site_info` before analyzing.
- The agent is strictly read-only: never modify or delete readings.
- Only authorized sites (SITE-42, SITE-17) may be queried.
