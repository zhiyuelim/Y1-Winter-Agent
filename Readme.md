# Year 1 Winter Agent Project

## Agent and System Specifications
This agent has the tools to both read and write directly from and to your outlook calendar

This agent has been tested on an NVIDIA RTX 3070.

The agent can be used on a machine other than the host machine.

Ensure HOST system has the following: 
1. Python 3.11+
2. Ollama
3. qwen3.5:4b model (`ollama pull qwen3.5:4b`)
4. NVIDIA GPU

Ensure the REMOTE machine has the following: 
1. Python 3.11+
2. Git

Ensure Microsoft app registration is done before proceeding with setting up the agent (One-Time Procedure)

## Microsoft app registration
1. Go to entra.microsoft.com, signed in with an account that has a directory (e.g. via Azure for Students).
2. Go to App registrations → New registration. 
    - If unable to find, simply type in "registrations" in the searchbar found at the top of the browser
    - For supported account types, choose the option including personal Microsoft accounts;
3. Leave the redirect URI field empty → Register.
4. Copy the Application (client) ID.
    - Keep this somewhere for easy access down the road
5. Under Authentication, set Allow public client flows to Yes → Save.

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
    run `pip install requests msal python-dotenv`
4. Provide the agent your client ID (from the app registration step above):
    run `Copy-Item .env.example .env` and input the required values


## Setup for use on Remote Machine
### On HOST machine:
1. Ensure Ollama is allowed through Windows Firewall on Private Networks
2. run `setx OLLAMA_HOST 0.0.0.0`, fully quit Ollama and reopen
3. get the required IP addresses with `ipconfig`
    - If using tailscale, 100.x.x.x
    - Else, IPv4 Address

### On REMOTE machine: 
- Mac OS:
    1. run `python3 -m venv .venv`
    2. run `source .venv/bin/activate`
    3. run `pip install requests msal python-dotenv`
    4. run `cp .env.example .env` and input the required credentials
        - Uncomment QWEN_API_URL in .env before proceeding and replace <host-IP> with the host machine's IP
- Windows:
    1. run `python -m venv .venv`
    2. run `.venv\Scripts\Activate.ps1`
    3. run `pip install requests msal python-dotenv`
    4. run `Copy-Item .env.example .env` and input the required credentials
        - Uncomment QWEN_API_URL in .env before proceeding and replace <host-IP> with the host machine's IP

## Running the programme
- On the FIRST run on each machine, the program prints a code and the microsoft.com/devicelogin link; sign in once, and later runs are silent
- Ensure ollama is running on HOST machine before use and run 
### On Mac/Linux: 
run `python3 main.py`
### On Windows: 
run `python main.py`

## Adding an Event
To add an event to the user's calendar, the agent utilises the add_event tool
1. Required Information:
    title, date, start, end
2. Optional Information: 
    venue
3. Example prompt: 
    Add a meeting for tomorrow from 1pm to 2pm taking place at school
4. What happens:
    - The tool first checks for any clashes in the user's current calendar
    - User will be prompted if they want to proceed should there be any clashes
    - If user chooses to proceed or no clash exists at all, a prompt will display the event details and asks for y/n
    - on y, the tool will write directly to Outlook

## Reading Events from Calendar
To get events from the user's calendar, the agent makes use of the get_events tool
1. Required Information: 
    date    
2. Example prompt: 
    What do I have on tomorrow

On success, the agent will read back all the active events on the date of interest 

## TO NOTE:
1. The Agent may assume and invent details the user did not give (e.g. start time), user should check the details before providing any confirmation
2. While the agent is able to understand relative dates, there is associated unreliability so do double check before adding events
3. Use of exact dates is more reliable than relative ones like "next Monday"
4. Use remote access only on the SAME HOME NETWORK, NEVER port-forward 11434. Use Tailscale as safe method
5. token_cache.json gives access to the user's calendar. It's excluded by .gitignore; never share or commit it.
6. Always ensure that your personal information (e.g. client ID) are stored in .env and that .env is excluded using .gitignore

## Ending the Session
Should user want to end the session, simply type "stop" and enter