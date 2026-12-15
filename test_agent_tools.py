
from agent_tools import get_lookup_tools

tools = get_lookup_tools()

print("Available LangChain Tools:")
for tool in tools:
    print("-", tool.name)
    print("  Description:", tool.description)

print("\nTesting outage lookup tool:")

result = tools[0].invoke({
    "location": "Chennai",
    "service": "Wi-Fi"
})

print(result)
