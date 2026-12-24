import os
from dotenv import load_dotenv
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import pytz
import pycountry




load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)


from google.adk.agents import Agent
from google.adk.tools import google_search
from google.genai import types
from google.adk.models.google_llm import Gemini


def current_date_and_time() -> (
    dict
):  # this fucntion tell the ai agent to return the current date and  time
    from datetime import datetime


    now = datetime.now()
    return {"current date and time is": now.strftime("%y-%m-%d %H:%M:%S")}

def get_country_timezone(country: str)-> dict:
    "'""""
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
    instruction="You are an agent whose role is only to provide the current date and time when asked any thing not related to date and time respond not related to what i was build for",
    output_key="search_results",
)

print(get_country_time("Uganda"))

print(get_country_time("Japan"))

print(get_country_time("United States"))

print(get_country_timezone("Russia"))