"""chat.py — WaterWatch agent loop (Modules 1-3).

Multi-turn chat using a local model via OpenAIModel pointed at Laguna
(http://localhost:8082/v1). The agent keeps conversation history across turns.

Run:

    cd /Users/unman/ws/waterwatch-agent
    source .venv/bin/activate
    python chat.py

Type 'quit', 'exit', or Ctrl+C to stop.
"""

from strands import Agent, AgentSkills
from strands.models.openai import OpenAIModel
from sensors import get_site_info, get_sensor_readings, analyze_readings
from hooks import LoggingHook, RateLimiterHook
from steering_handlers import investigation_handler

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


def main():
    model = OpenAIModel(
        client_args={
            "base_url": "http://localhost:8082/v1",
            "api_key": "not-needed-for-local",
        },
        model_id="laguna-xs-2.1",
    )
    agent = Agent(
        model=model,
        tools=[get_site_info, get_sensor_readings, analyze_readings],
        plugins=[
            AgentSkills(skills=["./skills"]),
            investigation_handler,
        ],
        hooks=[LoggingHook(), RateLimiterHook(max_calls=5)],
        system_prompt=SYSTEM_PROMPT,
    )

    print("WaterWatch agent (skills + steering) - type 'quit' to exit.")
    print("Try: \"Investigate SITE-42 for anomalies\"\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_input.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break
        if not user_input:
            continue

        print("\nAgent: ", end="")
        agent(user_input)
        print()


if __name__ == "__main__":
    main()
