# agents/itinerary_agent.py

from typing import Dict, Any
from datetime import datetime, timedelta

from langchain_openai import ChatOpenAI
from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompts import MessagesPlaceholder

from config.settings import OPENAI_API_KEY
from utils.logger import get_logger

from tools.flight_tool import search_flights
from tools.hotel_tool import recommend_hotels
from tools.places_tool import discover_places
from tools.weather_tool import lookup_weather
from tools.budget_tool import estimate_budget

logger = get_logger(__name__)


def create_itinerary_agent() -> AgentExecutor:
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not set in .env")

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.4,
    )

    tools = [
        search_flights,
        recommend_hotels,
        discover_places,
        lookup_weather,
        estimate_budget,
    ]

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are an intelligent AI travel planning assistant."),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_openai_tools_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True)


def plan_trip(
    user_query: str,
    origin: str,
    destination: str,
    start_date: str,
    num_days: int,
) -> Dict[str, Any]:
    """
    High-level function called from CLI or Streamlit
    """

    logger.info("Planning trip with agent...")
    executor = create_itinerary_agent()

    end_date = (
        datetime.fromisoformat(start_date)
        + timedelta(days=num_days - 1)
    ).date().isoformat()

    structured_input = f"""
    Origin: {origin}
    Destination: {destination}
    Start date: {start_date}
    End date: {end_date}
    Trip duration: {num_days} days
    Preferences: {user_query}
    """

    return executor.invoke({"input": structured_input})
