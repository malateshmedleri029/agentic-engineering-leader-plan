import sys

from strands import Agent
from strands.models import BedrockModel

from fde_lab.llm import LITE
from fde_lab.underwriting import get_guideline, missing_facts

agent = Agent(
    model=BedrockModel(model_id=LITE, temperature=0),
    tools=[get_guideline, missing_facts],
    system_prompt="You help an underwriter. Look up guidelines before you answer, and quote their number. "
                  "Never approve or decline. The underwriter decides.",
    callback_handler=None,
)
print(agent(" ".join(sys.argv[1:])))
print("\n--- what happened ---")
for message in agent.messages:
    for block in message["content"]:
        if "toolUse" in block:
            print("TOOL CALL  ", block["toolUse"]["name"], block["toolUse"]["input"])
        elif "toolResult" in block:
            print("TOOL RESULT", str(block["toolResult"]["content"])[:90])
        elif "text" in block:
            print(message["role"].upper().ljust(11), block["text"][:90].replace("\n", " "))
