import requests
import os
import msal
import dotenv
from datetime import date
from datetime import datetime

dotenv.load_dotenv()

from graph_tools import run_tool, tools


local_url = "http://localhost:11434/api/chat"
url = os.environ.get("QWEN_API_URL", local_url)
day = date.today().strftime("%A")
now = datetime.now().strftime("%H:%M:%S")
today = date.today().strftime("%d/%m/%Y" + " " + now)

messages = [
    {"role": "system", "content": "You are a helpful assistant that can manage a calendar. You can add events to the calendar using the 'add_event' tool. Today is " + day + ", " + today + ". You can check from the ICS calendar if there are any events on that day using the 'get_events' tool."}
]

while True: 
    user_input = input("User: ").strip()

    if user_input.lower() == "stop":
        break

    messages.append({"role": "user", "content": user_input})

    for step in range(10):  # Limit the number of steps to prevent infinite loops
        body = {
            "model": "qwen3.5:4b",
            "messages": messages,
            "tools": tools,
            "stream": False
        }

        response = requests.post(url, json=body)
        data = response.json()
        reply_message = data["message"]
        messages.append(reply_message)

        # --- No tool calls means this is the final answer ---
        if "tool_calls" not in reply_message:
            break

        # --- Otherwise, run every tool the model asked for ---
        for call in reply_message["tool_calls"]:
            name = call["function"]["name"]
            args = call["function"]["arguments"]
            print("[tool called]", name, args)

            result = run_tool(name, args)

            messages.append({"role": "tool", "tool_name": name, "content": str(result)})

    if "tool_calls" in reply_message:
        print("[stopped: hit the step limit]")

    print("Agent: " + reply_message["content"])