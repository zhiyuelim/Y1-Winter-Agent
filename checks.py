import os
import requests
from auth import get_token

MODEL = "qwen3.5:4b"

def check_settings():
    # Check if the GRAPH_CLIENT_ID environment variable is set
    if os.getenv("GRAPH_CLIENT_ID") == "your-client-id-here":
        print("GRAPH_CLIENT_ID is set to the placeholder value. Please set it to your actual client ID.")
        return False
    if not os.getenv("GRAPH_CLIENT_ID"):
        print("GRAPH_CLIENT_ID is not set. Please set it to your actual client ID.")
        return False

    return True

def check_ollama(url):
    # Check if the Ollama API is reachable
    tags_url = f"{url.replace('/api/chat', '/api/tags')}"
    try: 
        response = requests.get(tags_url, timeout = 5)
    except requests.exceptions.RequestException:
        print(f"Error connecting to Ollama API at {tags_url}. Please check the provided URL and your network connection.")
        return False
    
    if response.status_code != 200:
        try:
            error_message = response.json()['error']
        except (ValueError, KeyError, TypeError):
            error_message = response.text

        print(f"Error: Ollama API returned with status code: {response.status_code}, with message: {error_message}.")
        return False
    
    try:
        models_list = response.json().get("models", [])
        if MODEL not in [model["name"] for model in models_list]:
            print(f"Error: Model {MODEL} not found in Ollama API. Please check the model name and that Ollama has been installed.")
            return False
    except (ValueError, KeyError, AttributeError, TypeError):
        print(f"Error: Unexpected response format from Ollama API. Following is the raw response text: {response.text[:200]}")
        return False
    
    return True


def check_graph():
    # Check if the Microsoft Graph API is reachable and if the token can be acquired
    try:
        get_token()
    except Exception as e:
        print(f"Error acquiring token from Microsoft Graph API: {str(e)}. Please check your GRAPH_CLIENT_ID and network connection.")
        return False
    return True

def run_checks(url):
    # run each check in order; stop at the first failure
    if not check_settings():
        return False
    if not check_ollama(url):
        return False
    if not check_graph():
        return False
    return True