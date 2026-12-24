import os
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)



from google.adk.agents import Agent
from google.adk.tools import google_search
from google.genai import types
from google.adk.models.google_llm import Gemini


root_agent = Agent(
    name="tools_agent",
    description="An agent that uses tools to perform tasks.",
    # google_search grounding requires billing / Search Grounding quota on the Gemini API
    # tools=[google_search],
    model=Gemini(
        model=os.environ.get("GOOGLE_GENAI_MODEL", "gemini-3.5-flash-lite"),
        retry_options=types.HttpRetryOptions(initial_delay=5, attempts=3),
    ),
    instruction="You are a helpful assistant that answers questions and performs tasks using available tools when enabled.",
    output_key="search_results",
)
