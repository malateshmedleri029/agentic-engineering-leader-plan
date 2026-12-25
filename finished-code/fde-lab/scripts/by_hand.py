import json

from fde_lab.llm import ask, user
from fde_lab.tools import REGISTRY, TOOLS

messages = [user("What is the deductible in dollars on policy P-100?")]
while True:
    reply = ask(messages, tools=TOOLS)
    messages.append(reply.message)
    if not reply.calls:
        break
    results = []
    for call in reply.calls:
        print("MODEL ASKS:", call["name"], json.dumps(call["input"]))
        input("Press Enter to allow this call ")
        output = REGISTRY[call["name"]](**call["input"])
        print("WE RETURN:", output)
        results.append({"toolResult": {"toolUseId": call["toolUseId"], "content": [{"json": output}]}})
    messages.append({"role": "user", "content": results})
print("ANSWER:", reply.text)
