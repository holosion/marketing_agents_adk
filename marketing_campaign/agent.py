import os
try:
    from dotenv import load_dotenv
    load_dotenv()

    MODEL_NAME = os.environ.get("GOOGLE_GENAI_MODEL","gemini-2.0-flash")

except ImportError:
    print("warning: python-dotenv is not installed. please ensure that the api key is set")
    MODEL_NAME = "gemini-2.0-flash"

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.tools import google_search_tool 
from marketing_campaign.instructions import (
    MARKET_RESEARCH_INSTRUCTION,
    CAMPAIGN_ORCHESTRATOR_INSTRUCTION)

market_research_agent = LlmAgent(
    name = "Market Researcher",
    model = MODEL_NAME,
    instructions = MARKET_RESEARCH_INSTRUCTION,
    tools = [google_search_tool],
    output_key="market_research_summary"


)


campaign_orchestrator = SequentialAgent(
    name = "Marketing Campaign Orchestrator",
    description ="CAMPAIGN_ORCHESTRATOR_INSTRUCTION",
    sub_agents = [
        market_research_agent
    ]
)

root_agent = campaign_orchestrator