import requests
import os
import dotenv
import sys
import json
from datetime import date
from datetime import datetime

dotenv.load_dotenv()

from checks import run_checks, MODEL
from tools_graph import run_tool, tools


local_url = "http://localhost:11434/api/chat"
url = os.environ.get("QWEN_API_URL", local_url)
day = date.today().strftime("%A")
now = datetime.now().strftime("%H:%M:%S")
today = date.today().strftime("%d/%m/%Y" + " " + now)

messages = [
    {"role": "system", "content": "You are a helpful assistant that can manage a calendar. You can add events to the calendar using the 'add_event' tool. Today is " + day + ", " + today + ". You can check from the Outlook calendar if there are any events on that day using the 'get_events' tool."}
]
if not run_checks(url):
    sys.exit(1)
while True: 
    user_input = input("User: ").strip()

    if user_input.lower() == "stop":
        break

    messages.append({"role": "user", "content": user_input})
    reply_message = None

    for step in range(10):  # Limit the number of steps to prevent infinite loops
        body = {
            "model": MODEL,
            "messages": messages,
            "tools": tools,
            "stream": False
        }
        try: 
            response = requests.post(url, json=body, timeout = (5, 120))    
        except requests.exceptions.RequestException:
            print(f"Error connecting to Ollama API at {url}. Please check the provided URL and your network connection.")
            reply_message = None
            break
        if response.status_code != 200:
            try:
                error_message = response.json()['error']
            except (ValueError, KeyError):
                error_message = response.text
            print(f"Error: Ollama API returned status code {response.status_code}, with message: {error_message}.")
            reply_message = None
            break

        try: 
            reply_message = response.json()["message"]
        except (ValueError, KeyError):
            print(f"Error: Unexpected response format from Ollama API. Following is the raw response text: {response.text[:200]}")
            reply_message = None
            break
        messages.append(reply_message)

        # --- No tool calls means this is the final answer ---
        if "tool_calls" not in reply_message:
            break

        # --- Otherwise, run every tool the model asked for ---
        for call in reply_message["tool_calls"]:
            name = call["function"]["name"]
            args = call["function"]["arguments"]
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except ValueError:
                    result = f"Error: Invalid JSON arguments for tool '{name}': {args}"
                    messages.append({"role": "tool", "tool_name": name, "content": result}) 
                    print(result + " (skipping tool call)")   
                    continue
    
            print("[tool called]", name, args)
            result = run_tool(name, args)
            messages.append({"role": "tool", "tool_name": name, "content": str(result)})

    if reply_message is not None:
        if "tool_calls" in reply_message:
            print("[stopped: hit the step limit]")

        print("Agent: " + reply_message["content"])