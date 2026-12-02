import requests
import os

from datetime import date
from datetime import datetime
from icalendar import Calendar, Event
import uuid

local_url = "http://localhost:11434/api/chat"
url = os.environ.get("QWEN_API_URL", local_url)
ics_url = os.environ["OUTLOOK_ICS_URL"]

#tool
def add_event(title, event_date, start, end, venue=None):
    # 1. Turn the text into real datetimes
    start_dt = datetime.strptime(f"{event_date} {start}", "%d/%m/%Y %H:%M")
    end_dt = datetime.strptime(f"{event_date} {end}", "%d/%m/%Y %H:%M")

    # 2. Build the calendar container
    cal = Calendar()
    cal.add("prodid", "-//Winter Agent//EN")
    cal.add("version", "2.0")

    # 3. Build the event
    event = Event()
    event.add("uid", str(uuid.uuid4()))
    event.add("dtstamp", datetime.now())
    event.add("summary", title)
    event.add("dtstart", start_dt)
    event.add("dtend", end_dt)
    if venue is not None:
        event.add("location", venue)

    # 4. Put the event inside the calendar
    cal.add_component(event)

    # 5. Save it to a file
    filename = f"{title.replace(' ', '_')}_{event_date.replace('/', '_')}.ics"
    with open(filename, "wb") as f:
        f.write(cal.to_ical())

    return f"Created calendar file {filename} for '{title}' on {event_date} from {start} to {end}."

def get_events(query_date):
    target = datetime.strptime(query_date, "%d/%m/%Y").date()

    response = requests.get(ics_url)
    cal = Calendar.from_ical(response.content)

    found = []
    for event in cal.walk("VEVENT"):
        start = event.get("dtstart").dt
        if isinstance(start, datetime):
            start = start.astimezone()
            event_day = start.date()
            time_str = start.strftime("%H:%M")
        else:
            event_day = start
            time_str = "All day"

        if event_day == target:
            found.append(f"{event.get('summary')} at {time_str}")

    if len(found) == 0:
        return f"No events found for {query_date}."
    return "\n".join(found)


tools = [
    {
        "type": "function",
        "function": { 
            "name": "add_event",
            "description": "Add a new event to the calendar.",
            "parameters": {
                "type": "object",
                "properties": {
                   "title": {"type": "string", "description": "The title of the event."},
                   "event_date": {"type": "string", "description": "The date of the event in DD/MM/YYYY format."},
                   "start": {"type": "string", "description": "The start time of the event in 24-hour format (HH:MM)."},
                   "end": {"type": "string", "description": "The end time of the event in 24-hour format (HH:MM)."},
                   "venue": {"type": "string", "description": "The venue of the event (optional)."}
                },
                "required": ["title", "event_date", "start", "end"]
            }
        }
    },
    
   
    {
        "type": "function",
        "function": {
            "name": "get_events",
            "description": "Get events for a specific date.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query_date": {"type": "string", "description": "The date to check, in DD/MM/YYYY format."}
                },
                "required": ["query_date"]
            }
        }
    }
    
]
day = date.today().strftime("%A")
now = datetime.now().strftime("%H:%M:%S")
today = date.today().strftime("%d/%m/%Y" + " " + now)

messages = [
    {"role": "system", "content": "You are a helpful assistant that can manage a calendar. You can add events to the calendar using the 'add_event' tool. Today is " + day + ", " + today + ". You can check from the ICS calendar if there are any events on that day using the 'get_events' tool."}
]

def run_tool(name, args):
    try:
        if name == "add_event":
            return add_event(**args)
        elif name == "get_events":
            return get_events(**args)
        else:
            return f"Tool '{name}' not found."
    except Exception as e:
        return f"Error running tool '{name}': {str(e)}"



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