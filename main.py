import subprocess, sys
subprocess.check_call([sys.executable, "-m", "pip", "install", "ollama", "requests", "-q"])

import json
import requests
import ollama

# -----------------------------
# Model — must support tool calling
# Options: llama3.1, llama3.2, qwen2.5, mistral
# -----------------------------
MODEL = "llama3.2"

# -----------------------------
# Weather Function
# -----------------------------
def get_weather(latitude, longitude):
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}"
        f"&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
    )
    response = requests.get(url)
    data = response.json()
    current = data["current"]
    return {
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"]
    }

# -----------------------------
# Tool Definition
# -----------------------------
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather using latitude and longitude",
            "parameters": {
                "type": "object",
                "properties": {
                    "latitude": {
                        "type": "number",
                        "description": "Latitude of location"
                    },
                    "longitude": {
                        "type": "number",
                        "description": "Longitude of location"
                    }
                },
                "required": ["latitude", "longitude"]
            }
        }
    }
]

# -----------------------------
# User Query
# -----------------------------
user_query = "What is the weather in Patiala?"

messages = [
    {"role": "user", "content": user_query}
]

print(f"Using model: {MODEL}")
print(f"Query: {user_query}\n")

# -----------------------------
# First LLM Call
# -----------------------------
response = ollama.chat(
    model=MODEL,
    messages=messages,
    tools=tools
)

response_message = response.message

# -----------------------------
# Execute Tool
# -----------------------------
if response_message.tool_calls:

    tool_call = response_message.tool_calls[0]
    args = tool_call.function.arguments

    # Ensure Patiala coordinates are used
    if "Patiala" in user_query:
        args = {
            "latitude": 30.3398,
            "longitude": 76.3869
        }

    print(f"Calling tool: get_weather({args})")
    result = get_weather(args["latitude"], args["longitude"])
    print(f"Weather data: {result}\n")

    # Append assistant + tool result to messages
    messages.append({"role": "assistant", "content": "", "tool_calls": response_message.tool_calls})
    messages.append({
        "role": "tool",
        "content": json.dumps(result)
    })

    # -----------------------------
    # Second LLM Call
    # -----------------------------
    final_response = ollama.chat(
        model=MODEL,
        messages=messages
    )

    print("Agent Response:")
    print(final_response.message.content)

else:
    print("Agent Response:")
    print(response_message.content)