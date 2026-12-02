# Year 1 Winter Agent Project

## Agent Specifications
This agent has the tools to add events and get events from your calendar.

This agent has been tested on an NVIDIA RTX 3070.

The agent can be used on a machine other than the host machine.

Before use, ensure host system has the following: 
1. Python 3.11+
2. Ollama
3. qwen3.5:4b model (`ollama pull qwen3.5:4b`)
4. NVIDIA GPU

## Setup Procedure
1. Create a virtual environment:
    enter `python -m venv .venv`
2. Activate the Virtual Environment:
    enter `.venv\Scripts\Activate.ps1`
3. Install dependencies:
    run `pip install requests icalendar`
4. Get outlook calendar's ICS link and feed it to the agent:
    `$env:OUTLOOK_ICS_URL = "paste-your-ics-link-here"`. Repeat this in every new terminal on use.
5. For remote use:
    On HOST machine:
    1. run `ipconfig` to get desttop IPv4 address

    On REMOTE machine: 
    1. run `OUTLOOK_ICS_URL="your-ics-link"`
    2. run `export QWEN_API_URL = "http://<desktop-IPv4>:11434/api/chat"`
6. Ensure ollama is running before use and run `python main.py`

## Adding an Event
To add an event to your calendar, the agent utilises the add_event tool
1. Required Information:
    title, date, start, end
2. Optional Information: 
    venue
3. Example prompt: 
    Add a meeting for tomorrow from 1pm to 2pm taking place at school

On success, the agent will produce an ICS file for user to save to their outlook. This file can be found in the project folder

## Reading Events from Calendar
To get events from your calendar, the agent makes use of the get_events tool
1. Required Information: 
    date    
2. Example prompt: 
    What do I have on tomorrow

On success, the agent will read back all the active events on the date of interest 

## TO NOTE:
1. ICS link lives within environment and generated .ics files containing user schedule are kept out of git
2. Sync delays may happen and added events may not immediately be seen by the agent
3. While the agent is able to understand relative dates, there is associated unreliability so do double check before adding events
4. Use of exact dates is more reliable than relative ones like "next Monday"
5. Recurring events only show on the first instance

## Ending the Session
Should user want to end the session, simply type "stop" and enter