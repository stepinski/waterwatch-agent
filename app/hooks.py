"""
hooks.py — WaterWatch hooks for Module 2.

Hooks inject deterministic code into the agent loop at lifecycle events:
- BeforeInvocationEvent: start of each agent turn
- BeforeToolCallEvent: before each tool call

Per AGENTS.md: hooks are for observability/defense-in-depth. Authorization
is enforced at the tool level (sensors.py), not here.
"""

from strands.hooks import (
    HookProvider, HookRegistry,
    BeforeInvocationEvent, BeforeToolCallEvent,
)

# --- Configuration ---
MAX_TOOL_CALLS_PER_TURN = 5


class LoggingHook(HookProvider):
    """Logs every tool call for an audit trail."""

    def register_hooks(self, registry: HookRegistry) -> None:
        registry.add_callback(BeforeToolCallEvent, self.before_tool_call)

    def before_tool_call(self, event: BeforeToolCallEvent) -> None:
        """Called before each tool invocation."""
        name = event.tool_use["name"]
        args = event.tool_use.get("arguments", {})
        print(f"[HOOK] 📞 Calling {name} with args: {args}")


class RateLimiterHook(HookProvider):
    """Caps each tool at MAX_TOOL_CALLS_PER_TURN calls per agent turn."""

    def __init__(self, max_calls: int = MAX_TOOL_CALLS_PER_TURN):
        self.max_calls = max_calls
        self.counts: dict[str, int] = {}

    def register_hooks(self, registry: HookRegistry) -> None:
        registry.add_callback(BeforeInvocationEvent, self.reset)
        registry.add_callback(BeforeToolCallEvent, self.check)

    def reset(self, event: BeforeInvocationEvent) -> None:
        """Reset counts at the start of each invocation."""
        self.counts = {}

    def check(self, event: BeforeToolCallEvent) -> None:
        """Check and enforce the rate limit before each tool call."""
        name = event.tool_use["name"]
        self.counts[name] = self.counts.get(name, 0) + 1
        print(f"[HOOK] 📊 {name}: call {self.counts[name]}/{self.max_calls}")

        if self.counts[name] > self.max_calls:
            event.cancel_tool = (
                f"'{name}' hit the {self.max_calls}-call limit. "
                "Do NOT call this tool again."
            )
            print(f"[HOOK] 🚫 BLOCKED: {name} exceeded limit!")
