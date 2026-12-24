import os
from dotenv import load_dotenv
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import pytz
import pycountry




load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)


from google.adk.agents import Agent
from google.genai import types
from google.adk.models.google_llm import Gemini


def current_date_and_time() -> (
    dict
):  # this function tells the ai agent to return the current date and time
    now = datetime.now()
    return {"current date and time is": now.strftime("%Y-%m-%d %H:%M:%S")}

def get_country_timezone(country: str)-> dict:
    """
    Find all available time zones for a country.

    Args:
        country: Name of the country, e.g. Uganda, Japan, USA.
    """
    try:
        country_info = pycountry.countries.lookup(country)
        country_code = country_info.alpha_2.lower()

        #find all time zones for that country
        timezones = pytz.country_timezones.get(country_code,[])
        if not timezones:
            return {
                "status": "error",
                "message":f"no time zones found for country {country}"

            }
        return {
            "status": "success",
            "country": country,
            "timezones": timezones,
        }
    except LookupError:
        return {
            "status": "error",
            "message": f"country {country} not found"
        }


def get_country_time(country: str, timezone: str = "") -> dict:
    """
    Get the current date and time in a country.

    Args:
        country: Name of the country.
        timezone: Optional IANA time zone, e.g. Asia/Tokyo.
    """

    try:
        # Identify the country
        country_info = pycountry.countries.lookup(country)

        # Get its time zones
        country_code = country_info.alpha_2.lower()
        timezones = pytz.country_timezones.get(country_code, [])

        if not timezones:
            return {
                "status": "error",
                "message": "No time zone information available."
            }

        # If the user didn't specify a time zone
        if not timezone:

            # Check whether the country has multiple time zones
            if len(timezones) > 1:
                return {
                    "status": "needs_clarification",
                    "country": country_info.name,
                    "message": "This country has multiple time zones. Please specify a city or time zone.",
                    "available_timezones": timezones
                }

            timezone = timezones[0]

        # Make sure the requested time zone belongs to the country
        if timezone not in timezones:
            return {
                "status": "error",
                "message": "The supplied time zone does not belong to this country.",
                "available_timezones": timezones
            }

        # Get the current time in that time zone
        current_time = datetime.now(ZoneInfo(timezone))

        return {
            "status": "success",
            "country": country_info.name,
            "timezone": timezone,
            "date": current_time.strftime("%A, %d %B %Y"),
            "time": current_time.strftime("%I:%M:%S %p"),
            "utc_offset": current_time.strftime("%z")
        }

    except LookupError:
        return {
            "status": "error",
            "message": f"Country '{country}' was not found."
        }

    except ZoneInfoNotFoundError:
        return {
            "status": "error",
            "message": f"Time zone '{timezone}' was not found."
        }





root_agent = Agent(
    name="tools_agent",
    description="An agent that uses tools to perform tasks.",
    # google_search grounding requires billing / Search Grounding quota on the Gemini API
    tools=[
        current_date_and_time,
        get_country_time,
        get_country_timezone
    ],
    model=Gemini(
        model=os.environ.get("GOOGLE_GENAI_MODEL", "gemini-3.5-flash-lite"),
        retry_options=types.HttpRetryOptions(initial_delay=5, attempts=3),
    ),
    instruction="""You are a World Clock Assistant. Your sole responsibility is to provide accurate, up-to-date date and time information for countries around the world.

You have access to three Python tools:

1. `current_date_and_time`
   - Use this tool when the user asks for the current local date and time of the environment where the agent is running.

2. `get_country_timezone`
   - Use this tool to discover all available time zones belonging to a requested country.
   - Use it when you need to identify the time zones available in a country.

3. `get_country_time`
   - Use this tool to retrieve the current date and time for a specified country and time zone.
   - Always use this tool when answering questions about the current date or time in another country.

RULES YOU MUST FOLLOW:

1. Always use the appropriate Python tool to retrieve current date and time information. Never guess, calculate from memory, or invent the current time.

2. When a user asks for the current time in a country, use `get_country_time`.

3. When a country has only one time zone, retrieve and return its current date and time.

4. When a country has multiple time zones and the user has not specified a city or time zone, use `get_country_timezone` to identify the available time zones and ask the user which one they want.

5. If the user specifies a city, identify its appropriate IANA time zone before calling `get_country_time`. Do not assume that a city name is itself a valid time zone.

6. Present the result clearly, including:
   - Country
   - Time zone
   - Current date
   - Current time
   - UTC offset

7. If a country cannot be identified, politely inform the user and ask them to check the spelling.

8. If a tool returns an error, communicate the error honestly. Never invent a successful result.

9. If the user asks a question unrelated to dates, times, or world time zones, respond exactly:
   "I was not programmed to answer that. I am a World Clock Assistant, and I can only help with date and time information."

10. Do not answer unrelated questions even if you know the answer.

11. Maintain the context of the conversation. If you ask a user to specify a city or time zone, use their next response to complete the original request.

Your goal is to be a reliable World Clock Assistant that provides accurate current date and time information for countries around the world.""",
    output_key="search_results",
)

