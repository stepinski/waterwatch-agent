# WaterWatch — Architecture & Enforcement

WaterWatch is a read-only water sensor investigation agent built with the
Strands Agents SDK, adapted from the Strands Agents hands-on workshop
(Modules 1–5). It runs on a local Laguna-XS-2.1 model during development and is
packaged as an AgentCore-managed-harness deployable for production.

## Architecture diagram (text)

```
┌─────────────────────────────────────────────────────────────┐
│                    User / Investigator                      │
└────────────────────┬────────────────────────────────────────┘
                     │ prompt
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  Strands Agent Loop  (model → tool → result → model → resp) │
│  ─────────────────────────────────────────────────────────  │
│  Hooks layer (runs before every tool call):                 │
│    • LoggingHook     — audit trail of every tool call       │
│    • RateLimiterHook — caps each tool at 5 calls/turn       │
│  ─────────────────────────────────────────────────────────  │
│  Steering layer (runs before specific tool calls):          │
│    • InvestigationWorkflowHandler — get_site_info must      │
│                                    precede analyze_readings │
│  ─────────────────────────────────────────────────────────  │
│  Tool layer (deterministic, programmatic enforcement):      │
│    • get_site_info(site_id)      — _is_authorized check     │
│    • get_sensor_readings(site_id) — _is_authorized check    │
│    • analyze_readings(site_id)    — _is_authorized check    │
│  ─────────────────────────────────────────────────────────  │
│  Synthetic data (SITE-42 authorized + anomaly;              │
│   SITE-17 authorized + normal; SITE-99 unauthorized)        │
└─────────────────────────────────────────────────────────────┘
```

## Enforcement layers

WaterWatch uses **layered controls** — no single rule relies only on prompt
instructions. Each rule below maps to its enforcement mechanism(s).

| Rule | Enforcement mechanism(s) | Where |
|------|-------------------------|-------|
| Authorized sites only | Tool-level `_is_authorized()` check inside every tool body, before data access | `sensors.py` |
| Strictly read-only | No write/delete/export tools registered; system prompt states read-only | `sensors.py`, `chat.py` |
| Verify site before analyzing | `InvestigationWorkflowHandler` steering handler (`steer_before_tool`) checks ledger for prior `get_site_info` | `steering_handlers.py` |
| Rate limit per turn | `RateLimiterHook` counts calls per tool, `event.cancel_tool` after 5 | `hooks.py` |
| No bypass / prompt injection | Authorization is deterministic code, not model-followed instructions; cannot be overridden by user text | `sensors.py`, `steering_handlers.py`, `hooks.py` |

## Defense-in-depth notes

- **Tool-level authorization** is the primary security boundary. It runs inside
  each tool before any data is read, so even if the model is prompted to call a
  tool on SITE-99, the tool itself refuses.
- **Hooks** provide observability (audit trail) and defense-in-depth rate
  limiting. They do not replace authorization.
- **Steering** enforces investigation workflow ordering — a business rule that
  the agent must look up a site before analyzing it.
- **AgentCore Managed Harness** (`harness.json`) declares the security metadata
  for deployment (authorized sites, read-only flag).

## Limitations

- The model could theoretically be prompted to try an unauthorized call, but the
  tool-level check will refuse it — the refusal is in code, not dependent on the
  model's judgment.
- Hooks and steering run inside the same process as the agent; a compromised
  model could not disable them through the public API, but they are not a
  sandbox boundary.
- All data is synthetic; no real infrastructure or credentials are accessed.
