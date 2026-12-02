"""
steering_handlers.py — WaterWatch steering handlers for Module 3.

Deterministic handlers that enforce investigation workflow rules in the agent
loop. Per AGENTS.md: hooks + steering are defense-in-depth. Authorization is
enforced at the tool level (sensors.py); the handler here enforces proper
investigation ordering (verify site before analyzing).
"""

from strands.vended_plugins.steering import (
    SteeringHandler,
    Proceed,
    Guide,
    ToolSteeringAction,
    LedgerProvider,
)


class InvestigationWorkflowHandler(SteeringHandler):
    """Deterministic handler: enforce investigation workflow ordering.

    Rules:
    1. Must verify the site with get_site_info before calling analyze_readings.
    2. analyze_readings only runs on an authorized site that has been looked up.
    """

    name = "investigation-workflow"

    def __init__(self):
        super().__init__(context_providers=[LedgerProvider()])

    async def steer_before_tool(self, *, agent, tool_use, **kwargs) -> ToolSteeringAction:
        if tool_use.get("name") != "analyze_readings":
            return Proceed(reason="Not an analysis operation")

        site_id = tool_use.get("input", {}).get("site_id", "")
        print(f"[STEERING] 🔍 analyze_readings attempted for {site_id} — checking workflow...")

        ledger = self.steering_context.data.get("ledger", {})
        tool_calls = ledger.get("tool_calls", [])
        print(f"[STEERING] 📋 Ledger has {len(tool_calls)} tool calls")

        # Must have successfully looked up this site first
        site_verified = any(
            c.get("tool_name") == "get_site_info"
            and c.get("status") == "success"
            and c.get("input", {}).get("site_id") == site_id
            for c in tool_calls
        )
        if not site_verified:
            print(f"[STEERING] ⚠️  Blocked: must call get_site_info('{site_id}') first")
            return Guide(
                reason=(
                    f"You must verify {site_id} with get_site_info before running "
                    "analyze_readings. Call get_site_info first to confirm the site "
                    "exists and is authorized."
                )
            )

        print(f"[STEERING] ✅ Investigation workflow validated for {site_id} — proceeding")
        return Proceed(reason="Investigation workflow validated")


# Instantiate for use in chat.py
investigation_handler = InvestigationWorkflowHandler()
