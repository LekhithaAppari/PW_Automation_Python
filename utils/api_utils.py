import sys
import os
from typing import Any, Dict, Optional, Union
import requests

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from utils.config_reader import ConfigReader

JsonType = Union[Dict[str, Any], list, str, int, float, bool, None]


# Get base API URL from config
def get_base_api_url() -> str:
    return ConfigReader.get_property("apiBaseUrl")


def build_auth_headers(
    auth_token: str,
    tenant_id: str,

    extra_headers: Optional[Dict[str, str]] = None,
) -> Dict[str, str]:

    headers = {
        "tenantId": tenant_id,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"

    if extra_headers:
        headers.update(extra_headers)

    return headers


def _build_url(endpoint: str) -> str:
    if endpoint.startswith("http://") or endpoint.startswith("https://"):
        return endpoint

    base_url = get_base_api_url().rstrip("/")
    endpoint = endpoint.lstrip("/")
    return f"{base_url}/{endpoint}"


# ---------------------------- GET API ----------------------------

def get_api(
    endpoint: str,
    auth_token: str,    
    tenant_id: str,
    params: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
    timeout: int = 30,
) -> JsonType:

    url = _build_url(endpoint)
    req_headers = build_auth_headers(auth_token, tenant_id, headers)

    print("\n-------------------CALLING GET API-------------------")
    print(f"Full URL: {url}")

    if params:
        print("\nQuery Params:")
        print(params)

    response = requests.get(url, headers=req_headers, params=params, timeout=timeout)

    print(f"\nStatus Code: {response.status_code}")
    
    # Print response details for debugging
    if response.status_code != 200 and response.status_code != 304:
        print(f"\nNon-200 Status Code: {response.status_code}")
        print(f"Error Response Status: {response.status_code}")
        print(f"Error Response Body:")
        try:
            error_data = response.json()
            print(error_data)
        except:
            print(response.text)
        print(f"\nRequest Headers:")
        for key, value in req_headers.items():
            print(f"  {key}: {value}")
        response.raise_for_status()
    else:
        print("\nStatus code 200 or 304: Successful response.")

    try:
        data = response.json()
    except ValueError:
        data = response.text

    print("\n===== GET API RESPONSE =====")

    return data
