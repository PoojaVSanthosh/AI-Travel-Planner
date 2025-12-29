from typing import Dict, Any

from langchain_core.tools import tool

from config.constants import DEFAULT_DAILY_EXPENSE


@tool("estimate_budget")
def estimate_budget(
    flight_price: int,
    hotel_price_per_night: int,
    num_nights: int,
) -> Dict[str, Any]:
    """
    Estimate total trip budget.
    Includes flight, hotel, and daily local expenses.
    """

    hotel_cost = hotel_price_per_night * num_nights
    daily_expenses = DEFAULT_DAILY_EXPENSE * num_nights

    total_cost = flight_price + hotel_cost + daily_expenses

    return {
        "flight_cost": flight_price,
        "hotel_cost": hotel_cost,
        "daily_expenses": daily_expenses,
        "total_cost": total_cost,
        "currency": "INR",
    }
