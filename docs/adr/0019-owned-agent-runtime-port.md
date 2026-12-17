# Owned agent runtime port (AD-19)

All LLM work goes through the ShiftMind-owned `AgentRuntime` port. PydanticAI lives behind it in `backend/agent/`, and its messages, deferred calls, tool objects and events never become domain, persistence, browser or audit contracts. The earlier task-level `LLMProvider` seam was removed; do not bring it back. Version choice and spike results are in [AGENT-RUNTIME-DECISION.md](../AGENT-RUNTIME-DECISION.md).
