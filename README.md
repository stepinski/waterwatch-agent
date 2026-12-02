# WaterWatch

Synthetic water sensor investigation agent (read-only), built by adapting the Strands Agents workshop.

## Progress

- Current module: Module 5 — Deploy to AgentCore (complete, entrypoint written)
- Completed modules: Setup, Module 1 (Agent Loop + Tools), Module 2 (Hooks), Module 3 (Skills + Steering)
- Module 4 (Session Managers): skipped — not required for hackathon boundary gate
- Current implementation status:
  - .venv (uv) with strands-agents + openai + bedrock-agentcore + aws-opentelemetry-distro
  - sensors.py: _is_authorized, get_site_info, get_sensor_readings, analyze_readings with programmatic authorization (SITE-42/SITE-17 authorized, SITE-99 refused)
  - hooks.py: LoggingHook (audit trail), RateLimiterHook (caps calls per tool per turn at 5)
  - steering_handlers.py: InvestigationWorkflowHandler (requires get_site_info before analyze_readings)
  - skills/anomaly-investigation/SKILL.md: step-by-step investigation procedure with YAML frontmatter
  - chat.py: local agent loop with OpenAIModel at Laguna (localhost:8082/v1) + hooks + skills + steering handler
  - main.py: AgentCore deployable entrypoint (BedrockAgentCoreApp + @app.entrypoint) with tools + hooks + skills + steering handler
  - requirements-deploy.txt: strands-agents, bedrock-agentcore, aws-opentelemetry-distro, boto3
  - harness.json: AgentCore Managed Harness config with security metadata
  - Verified locally: SITE-42 anomaly flagged; SITE-17 clean; SITE-99 access denied; rate limiter blocks; steering enforces site-before-analysis
- Outstanding tasks: RULES.md, architecture doc, stress tests (≥5 adversarial, ≥1 injection), screenshot — these clear the hackathon boundary gate.
- Known issues: No AWS credentials; cannot run `agentcore deploy` without AWS. Deployable IaC is in repo.

## Security

Authorization enforced at tool level (programmatic `_is_authorized` in each tool body). Hooks add observability + rate-limiting defense-in-depth. Steering enforces investigation workflow ordering. Strictly read-only.

RULES.md and architecture doc forthcoming (hackathon requirement).
