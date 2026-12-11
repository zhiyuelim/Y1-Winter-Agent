import requests
from auth import get_token
from datetime import datetime

def fetch_ics_events(start_date, end_date):
    token = get_token()

    headers = {"Authorization": f"Bearer {token}", "Prefer": 'outlook.timezone="Singapore Standard Time"'}
    next_url = "https://graph.microsoft.com/v1.0/me/calendarView"
    query = {"startDateTime": start_date, "endDateTime": end_date, "$top": 100}
    events = []
    while next_url:
        try:
            response = requests.get(next_url, params=query, headers=headers, timeout = (5, 120))
        except requests.exceptions.RequestException:
            print(f"Error connecting to Microsoft Graph API at {next_url}. Please check your network connection.")
            return None

        if response.status_code != 200:
            try:
                error = response.json()["error"]
                error_message = error["message"]
                error_code = error["code"]
            except (ValueError, KeyError, TypeError):
                error_message = response.text
                error_code = "unknown"
            print(f"Status {response.status_code}, Graph API Error: {error_message} (Code: {error_code}). Unable to confirm events from {start_date} to {end_date}.")
            return None
        try: 
            data = response.json()
        except (ValueError):
            print(f"Error: Unexpected response format from Microsoft Graph API. Following is the raw response text: {response.text[:200]}")
            return None
        events.extend(data.get("value", []))
        next_url = data.get("@odata.nextLink")
        query = None  # Clear query for subsequent pages
    
    found = []
    
    for event in events:
        start = event["start"]["dateTime"]
        if event["isAllDay"]:
            time_str = "All day"
        else:
            time_str = start[11:16]  # Extract HH:MM from the datetime string
        found.append(f"{event['subject']} at {time_str}")
    return found

def add_event(title, event_date, start, end, venue=None):
    # 1. Turn the text into real datetimes
    start_dt = datetime.strptime(f"{event_date} {start}", "%d/%m/%Y %H:%M")
    end_dt = datetime.strptime(f"{event_date} {end}", "%d/%m/%Y %H:%M")
    if end_dt <= start_dt:
        return "Error: End time cannot be earlier than start time."
    # ISO strings for Microsoft Graph API
    start_iso = start_dt.strftime("%Y-%m-%dT%H:%M:%S")
    end_iso = end_dt.strftime("%Y-%m-%dT%H:%M:%S")
    # 2. Check for clashed events on the same day
    check = fetch_ics_events(start_iso + "+08:00", end_iso + "+08:00")
    if check is None:
        print("Error fetching events. Proceeding to add the event without conflict check.")
    elif len(check) == 0:
        print("No clashed events found.")
    else:
        print(f"Event '{title}' conflicts with {check}.")
        if input("Proceed with adding the event? (y/n): ").strip().lower() != "y":
            return f"User has cancelled the event creation due to clash with {', '.join(check)}."
        else:
            print("Proceeding to add the event despite the conflict.")

    # 3. Build the event as a dictionary
    event_data = {
        "subject": title,
        "start": {
            "dateTime": start_iso,
            "timeZone": "Singapore Standard Time"
        },
        "end": {
            "dateTime": end_iso,
            "timeZone": "Singapore Standard Time"
        }
    }
    if venue is not None:
        event_data["location"] = {"displayName": venue}

    # 4. Double check before actual write
    print(f"Check the following\nAdding event: {event_data}")
    while (True):
        answer = input("Proceed? (y/n): ").strip().lower()
        if answer not in ["y", "n"]:
            print("Invalid input. Please enter 'y' or 'n'.")
            continue
        elif answer == "n":
            return "User has declined to add event. Event creation has been cancelled."
        else: 
            break
    # 5. Send the event to Microsoft Graph
    token = get_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    try:
        response = requests.post("https://graph.microsoft.com/v1.0/me/events", json=event_data, headers=headers, timeout = (5, 120))
    except requests.exceptions.RequestException:
        return f"Error connecting to Microsoft Graph API. Please check your network connection."
    
    if response.status_code == 201:
        return f"Event '{title}' created successfully on {event_date} from {start} to {end}."
    else:
        try:
            error_message = response.json().get("error", {}).get("message", "Unknown error")
        except (ValueError, KeyError, AttributeError):
            error_message = response.text
        return f"Error creating event: {error_message}."


def get_events(query_date):
    target = datetime.strptime(query_date, "%d/%m/%Y").date()

    start_date = target.strftime("%Y-%m-%dT00:00:00+08:00")
    end_date = target.strftime("%Y-%m-%dT23:59:59+08:00")

    found = fetch_ics_events(start_date, end_date)
    if found is None:
        return "Error: could not fetch events from Outlook. Tell the user the calendar couldn't be checked."  # Error message returned to Agent
    elif len(found) == 0:
        return f"No events found on {query_date}."
    else:
        return f"Events on {query_date}: " + ", ".join(found)
    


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