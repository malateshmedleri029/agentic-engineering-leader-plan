import sys

from mcp import StdioServerParameters, stdio_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

from fde_lab.llm import LITE

hub = MCPClient(lambda: stdio_client(StdioServerParameters(command="uv", args=["run", "python", "-m", "fde_lab.hub"])))
with hub:
    agent = Agent(model=BedrockModel(model_id=LITE, temperature=0), tools=hub.list_tools_sync(), callback_handler=None,
                  system_prompt="You help underwriters. Use the hub's tools for every fact. Never invent one.")
    print(agent(" ".join(sys.argv[1:])))
