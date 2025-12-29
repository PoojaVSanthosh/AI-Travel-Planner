from langchain_core.tools import tool
from utils.json_reader import load_json

@tool
def search_flights(origin: str, destination: str):
    """
    Search flights between two cities.
    Falls back to cheapest available flight if no exact match exists.
    """
    flights = load_json("data/flights.json")

    # Step 1: Exact match
    exact = [
        f for f in flights
        if f["from"].lower() == origin.lower()
        and f["to"].lower() == destination.lower()
    ]

    if exact:
        exact.sort(key=lambda x: x["price"])
        return exact

    # Step 2: Fallback (cheapest overall)
    flights.sort(key=lambda x: x["price"])
    fallback = flights[0]

    fallback["note"] = (
        f"No direct flight found from {origin} to {destination}. "
        "Showing closest available option."
    )

    return [fallback]
