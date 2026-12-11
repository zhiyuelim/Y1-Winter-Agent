import msal
import os


SCOPES = ["Calendars.ReadWrite"]
AUTHORITY = "https://login.microsoftonline.com/consumers"
CACHE_FILE = "token_cache.json"

def get_token():
    CLIENT_ID = os.environ["GRAPH_CLIENT_ID"]
    cache = msal.SerializableTokenCache()
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            cache.deserialize(f.read())

    app = msal.PublicClientApplication(CLIENT_ID, authority=AUTHORITY, token_cache=cache)

    result = None
    accounts = app.get_accounts()
    if accounts:
        result = app.acquire_token_silent(SCOPES, account=accounts[0])

    if not result:
        flow = app.initiate_device_flow(scopes=SCOPES)
        if "user_code" not in flow:
            raise Exception(f"Failed to create device flow. Error: {flow.get('error')}, Description: {flow.get('error_description')}.")
        print(flow["message"])
        result = app.acquire_token_by_device_flow(flow)

    if cache.has_state_changed:
        with open(CACHE_FILE, "w") as f:
            f.write(cache.serialize())

    if "access_token" not in result:
        raise Exception(result.get("error_description"))
    return result["access_token"]