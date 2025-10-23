"""
A weather application server using FastMCP framework.

This module is designed to initialize a FastMCP application named "Weather."
It defines constants for interacting with the National Weather Service (NWS) API.

Constants:
    NWS_API_BASE: The base URL of the National Weather Service API.
    USER_AGENT: The user agent string used for API requests.
"""

from http import HTTPStatus
from typing import Any

from mcp.server import FastMCP
import httpx

app = FastMCP("Weather")

# constants definitions
_NWS_API_BASE = "https://api.weather.gov"
_USER_AGENT = "weather-app/1.0"


async def get_weather(url: str) -> dict[str, Any] | None:
    """
    Fetches weather information asynchronously from the specified URL.

    This function uses an asynchronous HTTP request to retrieve weather data in
    JSON format from the given URL. If the request or data parsing fails, it
    returns None.
    Args:
        url (str): The URL to fetch the weather data from.
    Returns:
        dict[str, Any] | None: A dictionary containing weather data if the request
        is successful, otherwise None.
    """
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            url,
            headers={"User-Agent": _USER_AGENT, "Accept": "application/geo+json"},
            timeout=30,
        )
        return resp.json() if resp.status_code == HTTPStatus.OK else None


def format_response(response: dict[str, Any]) -> str:
    """
    Formats the response dictionary into a readable string.

    This function retrieves specified properties from the response dictionary
    and formats them into a human-readable string. The properties include event
    name, area description, severity, description, and any special instructions.
    If a property is missing from the response, a default value is used.

    Args:
        response (dict[str, Any]): A dictionary containing event information.
            The expected keys include "properties" with sub-keys like "event",
            "areaDesc", "severity", "description", and "instruction".

    Returns:
        str: A formatted string summarizing key details from the event response.
    """
    props = response.get("properties", {})
    return f"""
            Event: {props.get("event", "Unknown")}
            Area: {props.get("areaDesc", "Unknown")}
            Severity: {props.get("severity", "Unkown")}
            Description: {props.get("description", "No description")}
            Instructions: {props.get("instruction", "No specific instructions provided")}
            """


@app.tool()
async def get_alerts(state: str) -> str:
    """
    Gets weather alerts for a US state.
    Args:
        state (str): Two-letter US state code (e.g. CA, NY)

    Returns:
        str: A formatted string summarizing key details from the state response.
    """
    url = f"{_NWS_API_BASE}/alerts/active/area/{state}"
    data = await get_weather(url)
    if not data or "features" not in data:
        return "Unable to fetch alerts or no alerts found."

    if not data["features"]:
        return "No active alerts for this state"

    return "\n---\n".join(
        [format_response(_feature) for _feature in data["features"] if _feature]
    )
