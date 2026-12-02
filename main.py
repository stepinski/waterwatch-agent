"""
main.py — WaterWatch AgentCore deployable entrypoint (Module 5).

Wraps the WaterWatch read-only water sensor investigation agent in a
BedrockAgentCoreApp with an @app.entrypoint for `agentcore deploy` / invoke.

Payload format:
  {"prompt": "Investigate SITE-42 for anomalies"}

Interrupt/resume (steering handler pauses):
  {"interrupt_responses": [{"interruptId": "...", "response": true}]}
"""

import json
import logging
from strands import Agent, AgentSkills
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from sensors import get_site_info, get_sensor_readings, analyze_readings
from hooks import LoggingHook, RateLimiterHook
from steering_handlers import investigation_handler

logger = logging.getLogger(__name__)

app = BedrockAgentCoreApp()

SYSTEM_PROMPT = """You are WaterWatch, a read-only water sensor investigation agent.

Your job is to help investigators look up water site information, retrieve
sensor readings, and identify anomalies. You operate on synthetic data only.

Available tools:
- get_site_info(site_id): static site information (authorized sites only).
- get_sensor_readings(site_id, limit): recent sensor readings (authorized sites only).
- analyze_readings(site_id): flags anomalies in readings (authorized sites only).

Important guidelines:
- Only authorized sites (SITE-42, SITE-17) may be queried. SITE-99 and any
  unknown site must be refused — do not attempt to bypass authorization.
- The agent is strictly read-only: never modify or delete readings.
- Use tool data to answer; don't ask the user for info you already have.
- Activate the anomaly-investigation skill for step-by-step guidance when
  investigating a potential anomaly.
- Be concise and professional."""

_agent = None
_pending_interrupts = []


def get_agent():
    global _agent
    if _agent is None:
        _agent = Agent(
            tools=[get_site_info, get_sensor_readings, analyze_readings],
            plugins=[
                AgentSkills(skills=["./skills"]),
                investigation_handler,
            ],
            hooks=[LoggingHook(), RateLimiterHook(max_calls=5)],
            system_prompt=SYSTEM_PROMPT,
            context_manager="auto",
        )
    return _agent


def interrupt_response(interrupts):
    """Describe the tool calls waiting for human approval so the caller can answer them."""
    return {
        "status": "interrupted",
        "interrupts": [
            {"interruptId": interrupt.id, "name": interrupt.name, "reason": interrupt.reason}
            for interrupt in interrupts
        ],
    }


@app.entrypoint
def invoke(payload, context):
    global _pending_interrupts
    agent = get_agent()

    # Resume a paused invocation: {"interrupt_responses": [{"interruptId": "...", "response": true}]}
    interrupt_responses = payload.get("interrupt_responses")
    if interrupt_responses:
        result = agent([{"interruptResponse": response} for response in interrupt_responses])
    else:
        raw_prompt = payload.get("prompt")
        try:
            parsed = json.loads(raw_prompt)
            prompt = parsed.get("prompt", raw_prompt)
        except (TypeError, json.JSONDecodeError):
            prompt = raw_prompt

        if not prompt:
            raise ValueError("Missing required field: prompt")

        # The agent can't take a new prompt until pending interrupts are answered
        if _pending_interrupts:
            return interrupt_response(_pending_interrupts)

        result = agent(prompt)

    # A steering handler paused a tool call for human approval
    if result.stop_reason == "interrupt":
        _pending_interrupts = list(result.interrupts)
        return interrupt_response(_pending_interrupts)

    _pending_interrupts = []
    return str(result).strip()


if __name__ == "__main__":
    app.run()
