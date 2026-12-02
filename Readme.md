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

Remote Machine needs the following: 
1. Python 3.11+

## Getting the Code
1. Get the code:
    run `git clone <repo_URL>`
    run `cd Y1-Winter-Agent`

## Setup for use on Host Machine
1. Create a virtual environment:
    run `python -m venv .venv`
2. Activate the Virtual Environment:
    run `.venv\Scripts\Activate.ps1`
3. Install dependencies:
    run `pip install requests icalendar`
4. Get outlook calendar's ICS link and feed it to the agent:
    `$env:OUTLOOK_ICS_URL = "paste-your-ics-link-here"`. Repeat this in every new terminal on use.

## Setup for use on Remote Machine
### On HOST machine:
1. Ensure Ollama is allowed through Windows Firewall on Private Networks
2. run `setx OLLAMA_HOST 0.0.0.0`, fully quit Ollama and reopen
3. run `ipconfig` to get desktop IPv4 address

### On REMOTE machine: 
- Mac OS:
    1. run `python3 -m venv .venv`
    2. run `source .venv/bin/activate`
    3. run `pip install requests icalendar`
    4. run `export OUTLOOK_ICS_URL="your-ics-link"`
    5. run `export QWEN_API_URL="http://<desktop-IPv4>:11434/api/chat"`
- Windows:
    1. run `python -m venv .venv`
    2. run `.venv\Scripts\Activate.ps1`
    3. run `pip install requests icalendar`
    4. run `$env:OUTLOOK_ICS_URL = "your-ics-link"`
    5. run `$env:QWEN_API_URL = "http://<desktop-IPv4>:11434/api/chat"`
        
## Running the programme
Ensure ollama is running on HOST machine before use and run 
### On Mac/Linux: 
run `python3 main.py`
### On Windows: 
run `python main.py`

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
6. Use remote access only on the SAME HOME NETWORK, NEVER port-forward 11434. Use Tailscale as safe method

## Ending the Session
Should user want to end the session, simply type "stop" and enter