import os
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)

    MODEL_NAME = os.environ.get("GOOGLE_GENAI_MODEL","gemini-2.5-flash")

except ImportError:
    print("warning: python-dotenv is not installed. please ensure that the api key is set")
    MODEL_NAME = "gemini-2.5-flash"

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.tools import google_search
from marketing_campaign.instructions import (
    MARKET_RESEARCH_INSTRUCTION,
    CAMPAIGN_ORCHESTRATOR_INSTRUCTION)

market_research_agent = LlmAgent(
    name = "Market_Researcher",
    model = MODEL_NAME,
    instruction = MARKET_RESEARCH_INSTRUCTION,
    tools = [google_search],
    output_key="market_research_summary",
    retry_config={
        "max_attempts": 5,
        "initial_delay": 2.0,
        "max_delay": 30.0,
        "backoff_factor": 2.0,
    },
)


campaign_orchestrator = SequentialAgent(
    name = "marketing_campaign_orchestrator",
    description = CAMPAIGN_ORCHESTRATOR_INSTRUCTION,
    sub_agents = [
        market_research_agent
    ]
)

root_agent = campaign_orchestrator