# WaterWatch

Synthetic water sensor investigation agent (read-only), built by adapting the Strands Agents workshop.

## Progress

- Current module: Module 3 — Skills + Steering (complete)
- Completed modules: Setup, Module 1 (Agent Loop + Tools), Module 2 (Hooks), Module 3 (Skills + Steering)
- Current implementation status:
  - .venv (uv) with strands-agents + openai
  - sensors.py: _is_authorized, get_site_info, get_sensor_readings, analyze_readings with programmatic authorization (SITE-42/SITE-17 authorized, SITE-99 refused)
  - hooks.py: LoggingHook (audit trail of every tool call), RateLimiterHook (caps calls per tool per turn at 5, blocks via event.cancel_tool)
  - steering_handlers.py: InvestigationWorkflowHandler (requires get_site_info before analyze_readings)
  - skills/anomaly-investigation/SKILL.md: step-by-step investigation procedure with YAML frontmatter
  - chat.py: Agent loop with OpenAIModel at Laguna (localhost:8082/v1) + hooks + skills + steering handler
  - Verified: SITE-42 anomaly (8.7 mg/L) flagged via skill-guided procedure; SITE-17 clean; SITE-99 access denied; rate limiter blocks 6th+ call; steering enforces site-before-analysis
- Outstanding tasks: Module 4 — Session Managers (optional/persistent memory).
- Known issues: No AWS/Bedrock credentials; using local Laguna model via OpenAIModel (LiteLLMModel validates API key against OpenAI, so switched to OpenAIModel).

## Security

Authorization is enforced at the tool level (programmatic `_is_authorized` check inside each tool), not just via prompt. Hooks add observability + defense-in-depth rate limiting. Steering enforces investigation workflow ordering. The agent is strictly read-only.

See `AGENTS.md` for security requirements and constraints.
