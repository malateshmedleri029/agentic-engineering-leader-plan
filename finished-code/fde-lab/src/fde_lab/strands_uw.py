from typing import Any

from strands import Agent
from strands.models import BedrockModel
from strands.tools import PythonAgentTool
from strands.types.tools import ToolResult, ToolUse

from fde_lab.agent import run_tool
from fde_lab.llm import LITE
from fde_lab.uw_agent import SYSTEM, Trace, toolbox


def triage(email: str, model: Any = None) -> Trace:
    specs, registry = toolbox()

    def call(tool: ToolUse, **_: Any) -> ToolResult:
        result = run_tool(dict(tool), registry)["toolResult"]
        return ToolResult(toolUseId=tool["toolUseId"], status=result.get("status", "success"), content=result["content"])

    tools = [PythonAgentTool(s["toolSpec"]["name"], s["toolSpec"], call) for s in specs["tools"]]
    agent = Agent(model=model or BedrockModel(model_id=LITE, temperature=0, max_tokens=1000), tools=list(tools),
                  system_prompt=SYSTEM, callback_handler=None)
    result = agent(f"<email>\n{email}\n</email>", limits={"turns": 8})
    calls = [{"name": b["toolUse"]["name"], "input": b["toolUse"]["input"]}
             for m in agent.messages for b in m["content"] if "toolUse" in b]
    usage = result.metrics.accumulated_usage
    return Trace(email=email, calls=calls, note=str(result), tokens=usage["totalTokens"])
