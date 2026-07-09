import sys
import os
import json

sys.path.append("/home/harsha/Desktop/log-interaction-screen/hcp-crm-api")
from agent import get_agent

from dotenv import load_dotenv
load_dotenv('/home/harsha/Desktop/log-interaction-screen/hcp-crm-api/.env')

agent = get_agent()
config = {"configurable": {"thread_id": "test_1"}}

print("--- TEST 1: Log Interaction ---")
msg1 = "Today I met with Dr. Smith and discussed product X efficiency. The sentiment was positive and I shared the brochures."
res = agent.invoke({"messages": [("user", msg1)]}, config)
for m in res["messages"]:
    if hasattr(m, "tool_calls") and m.tool_calls:
        print(f"Tool Called: {m.tool_calls}")
    if hasattr(m, "content") and m.name in ["log_interaction", "edit_interaction"]:
        print(f"Tool Response: {m.content}")

print("\n--- TEST 2: Edit Interaction ---")
msg2 = "Sorry, the name was actually Dr. John and the sentiment was negative."
res2 = agent.invoke({"messages": [("user", msg2)]}, config)
for m in res2["messages"]:
    if hasattr(m, "tool_calls") and m.tool_calls:
        print(f"Tool Called: {m.tool_calls}")
    if hasattr(m, "content") and m.name in ["log_interaction", "edit_interaction"]:
        print(f"Tool Response: {m.content}")
