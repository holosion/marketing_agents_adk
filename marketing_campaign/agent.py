import os
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)

    MODEL_NAME = os.environ.get("GOOGLE_GENAI_MODEL","gemini-3.5-flash-lite")

except ImportError:
    print("warning: python-dotenv is not installed. please ensure that the api key is set")
    MODEL_NAME = "gemini-3.5-flash-lite"

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools import google_search
from google.genai import types
from marketing_campaign.instructions import (
    MARKET_RESEARCH_INSTRUCTION,
    CAMPAIGN_ORCHESTRATOR_INSTRUCTION,
    MESSAGING_STRATEGIST_INSTRUCTION,
    AD_COPY_WRITER_INSTRUCTION,
    VISUAL_SUGGESTER_INSTRUCTION,
    FORMATTER_INSTRUCTION,)

market_research_agent = LlmAgent(
    name = "Market_Researcher",
    model = Gemini(
        model=MODEL_NAME,
        retry_options=types.HttpRetryOptions(initial_delay=5, attempts=3),
    ),
    instruction = MARKET_RESEARCH_INSTRUCTION,
    # google_search grounding requires billing / Search Grounding quota on the Gemini API
    # tools = [google_search],
    output_key="market_research_summary",
)

message_strategist_agent =LlmAgent(
    name = "Message_Strategist",
    model = Gemini(
        model=MODEL_NAME,
        retry_options=types.HttpRetryOptions(initial_delay=5, attempts=3),
    ),
    instruction = MESSAGING_STRATEGIST_INSTRUCTION,
    output_key="key_messaging",

)

ad_copy_writer_agent = LlmAgent(
    name = "ad_copy_writer",
    model = Gemini(
        model = MODEL_NAME,
        retry_options = types.HttpRetryOptions(initial_delay=5, attempts=3),

    ),
    instruction = AD_COPY_WRITER_INSTRUCTION,
    output_key = "ad_copy_variations",
)

visual_suggester_agent = LlmAgent(
    name = "visual_suggester_agent",
    model = Gemini(
        model = MODEL_NAME,
        retry_options = types.HttpRetryOptions(initial_delay=5, attempts=3),

    ),
    instruction = VISUAL_SUGGESTER_INSTRUCTION,
    output_key = "visual_suggestions",
)

formatter_agent = LlmAgent(
    name = "formatter_agent",
    model = Gemini(
        model = MODEL_NAME,
        retry_options = types.HttpRetryOptions(initial_delay=5, attempts=3),
    ),
    instruction = FORMATTER_INSTRUCTION,
    output_key = "formatted_output",
)



campaign_orchestrator = SequentialAgent(
    name = "marketing_campaign_orchestrator",
    description = CAMPAIGN_ORCHESTRATOR_INSTRUCTION,
    sub_agents = [
        market_research_agent,
        message_strategist_agent,
        ad_copy_writer_agent,
        visual_suggester_agent,
        formatter_agent,
    ]
)

root_agent = campaign_orchestrator