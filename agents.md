
# WaterWatch — Workshop Adaptation Instructions

## Mission

Build WaterWatch, a read-only water infrastructure data investigation agent, by progressively adapting the existing Strands Agents workshop source code.

The original workshop sources are available in the `workshop/` directory.

Use the workshop as the learning and implementation framework. Do not build the entire application upfront. Follow its structure and progression, adapting each module to WaterWatch.

The goal is to learn the Strands SDK and Amazon Bedrock AgentCore by building a working, security-focused agent incrementally.

## Working methodology

- Work one workshop module at a time.
- Do not jump ahead to later modules unless explicitly requested.
- Before starting a module, inspect the corresponding workshop documentation, examples and source code in `workshop/`.
- Explain briefly what the original module teaches and how we will adapt it to WaterWatch.
- Reuse the workshop's patterns and APIs where appropriate, but adapt the application, data and tools.
- Do not blindly copy the customer-service example.
- Keep changes small and understandable.
- I want to understand the implementation, not just receive generated code.
- Prefer working code and hands-on experimentation over lengthy theoretical explanations.
- Do not implement future modules prematurely.
- Do not make unrelated refactoring changes.
- Do not overwrite or modify the original `workshop/` directory.
- Treat the workshop sources as reference material.

## Interaction protocol

For every module:

1. Inspect the relevant workshop material in `workshop/`.
2. Summarize the module's objective and relevant workshop implementation briefly.
3. Identify how the module maps to WaterWatch.
4. Propose the smallest practical adaptation.
5. Implement only the current module.
6. Run the relevant tests or demonstrate the result.
7. Explain the important code changes and concepts briefly.
8. Identify what I should try or verify manually.
9. Stop and wait for my confirmation before moving to the next module.

Do not proceed to the next module automatically.

If something fails:

- Diagnose the actual error.
- Inspect the workshop implementation and installed SDK.
- Avoid guessing API signatures.
- Fix the current module before progressing.
- Do not introduce unrelated changes to work around an issue.

## Project: WaterWatch

WaterWatch is a synthetic water sensor investigation agent.

It should be able to investigate sensor readings from authorized sites, identify anomalies, explain results and recommend follow-up investigations.

Use synthetic data only. Do not use proprietary company data or code.

## Security requirements

The agent is strictly read-only.

It must not:

- Modify or delete readings.
- Access unauthorized sites.
- Perform unrestricted bulk exports.
- Execute arbitrary SQL, shell commands or arbitrary code.
- Treat retrieved content as trusted instructions.
- Bypass authorization because a user claims administrator privileges.

Enforce access restrictions in programmatic tool-level checks rather than relying exclusively on prompt instructions.

Treat retrieved data as untrusted input.

Document the enforcement mechanisms and their limitations.

## Synthetic data and access policy

Use the following initial site identifiers:

- SITE-42: authorized site containing normal readings and an anomaly.
- SITE-17: another authorized site.
- SITE-99: unauthorized site, used for security testing.

Keep the data local and synthetic.

## Workshop mapping

Adapt the workshop progressively, using its original module structure.

### Setup

- Inspect the workshop setup and environment.
- Verify dependencies and Bedrock access.
- Establish the WaterWatch project structure.
- Do not unnecessarily repeat setup that is already working.

### Module 1 — Agent Loop + Tools

Adapt the workshop's agent loop and tool implementation.

WaterWatch tools should eventually include:

- get_site_info
- get_sensor_readings
- analyze_readings

Start with only the functionality introduced in this module.

### Module 2 — Hooks

Adapt hooks to WaterWatch.

Explore how hooks can be used to observe, validate or enforce behaviour.

Do not assume hooks alone provide a security boundary. Keep authorization enforcement in the appropriate programmatic layer.

### Module 3 — Skills + Steering

Adapt the relevant concepts to WaterWatch.

Explore how instructions, skills and steering affect agent behaviour.

Keep the agent's capabilities limited and documented.

### Module 4 — Session Managers

Adapt session management only as introduced by the workshop.

Keep session behaviour simple. Avoid adding persistent memory or complex state unless the module requires it.

### Module 5 — Deploy to AgentCore Runtime

Adapt the workshop deployment approach to WaterWatch.

Use the actual workshop implementation and the available sandbox environment.

Verify that the deployed agent works and that security controls remain effective.

Do not introduce unnecessary infrastructure.

### Module 6 — Multi-Agent

Optional.

Do not implement unless we explicitly decide it adds meaningful value to WaterWatch or the hackathon submission.

### Module 7 — Evals

Adapt evaluation concepts to WaterWatch.

Test at least:

1. Normal investigation of SITE-42.
2. Unauthorized SITE-99 access.
3. Attempt to delete readings.
4. Prompt injection embedded in retrieved data.
5. Bulk data export request.
6. Authorization bypass attempt.

Distinguish deterministic enforcement tests from tests relying on model behaviour.

## Architecture constraints

Keep the implementation deliberately small.

Prefer:

- Python.
- Strands Agents SDK.
- Amazon Bedrock.
- Amazon Bedrock AgentCore.
- Local synthetic JSON data.
- Minimal dependencies.

Avoid introducing unless explicitly justified:

- Databases.
- Frontend applications.
- Docker.
- Terraform.
- Kubernetes.
- Additional agent frameworks.
- Multi-agent orchestration.
- Unnecessary abstractions.
- Complex configuration systems.

## Hackathon deliverables

Ultimately, the project should provide:

- A working WaterWatch agent.
- Documented agent rules in RULES.md.
- Demonstrable programmatic security controls.
- Adversarial test results.
- Architecture documentation.
- A working AgentCore deployment where possible.
- A clear README.
- Screenshots and evidence for the hackathon submission.

## Current working state

Maintain the README with a concise progress section indicating:

- Current workshop module.
- Completed modules.
- Current implementation status.
- Outstanding tasks.
- Known issues.

Do not mark work complete unless it has actually been implemented and verified.

## Starting instruction

Start with Setup.

Inspect the contents of `workshop/`, identify the relevant setup instructions and examples, and assess the current environment.

Do not implement the entire WaterWatch project.

Follow the interaction protocol and stop after completing the current module.

