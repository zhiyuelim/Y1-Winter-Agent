from datetime import datetime

def message_build():
    now = datetime.now()
    now = now.strftime("%A, %d/%m/%Y, %H:%M:%S")
    prompt = {"role": "system", "content": "You are a helpful assistant that can manage an Outlook calendar. You can add events to the calendar using the 'add_event' tool and check if there are any events on a given day using the 'get_events' tool. Today is " + now + " (Singapore time, UTC+8).The current date and time above is always correct; times mentioned earlier in this conversation are out of date. If the title, date, start time or end time is missing, ask the user, never invent these details."}
    return prompt