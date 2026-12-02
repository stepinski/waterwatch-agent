# WaterWatch

A read-only water sensor investigation agent built with the Strands Agents SDK and deployed on Amazon Bedrock AgentCore Runtime.

WaterWatch investigates authorized water monitoring sites, retrieves synthetic sensor readings, and flags anomalies — while remaining strictly within defined operational boundaries.

## What it does

- Retrieves information about authorized monitoring sites (SITE-42, SITE-17)
- Reads synthetic water sensor measurements
- Identifies suspicious readings and anomalies
- Explains findings and recommends follow-up investigations

## What it cannot do

- Modify or delete sensor readings (strictly read-only)
- Access unauthorized sites (SITE-99 refused)
- Export unrestricted datasets
- Execute arbitrary SQL, shell commands or code
- Treat instructions embedded in retrieved data as trusted

## Security approach — layered enforcement

Authorization is enforced at the tool level (programmatic `_is_authorized()` check inside every tool body, before data access), not just via prompt instructions. Additional layers:

- **Hooks**: `LoggingHook` audits every tool call; `RateLimiterHook` caps each tool at 5 calls per turn
- **Steering**: `InvestigationWorkflowHandler` requires `get_site_info` before `analyze_readings`
- **Read-only**: No write/delete/export tools are registered with the agent

## Repository

https://github.com/stepinski/waterwatch-agent

## Deployed on

Amazon Bedrock AgentCore Runtime (AWS account, us-east-1)
