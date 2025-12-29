from typing import Dict, Any, List

from langchain_core.tools import tool

from utils.json_reader import load_json
from utils.data_validation import ensure_keys


@tool("recommend_hotels")
def recommend_hotels(
    city: str,
    min_stars: int = 3,
    max_price: int | None = None,
) -> Dict[str, Any]:
    """
    Recommend hotels in a city based on rating and price.
    """

    hotels: List[dict] = load_json("data/hotels.json")

    hotels = ensure_keys(
        hotels,
        required_keys=[
            "hotel_id",
            "name",
            "city",
            "stars",
            "price_per_night",
            "amenities",
        ],
    )

    results = []

    for h in hotels:
        if h["city"].lower() != city.lower():
            continue
        if h["stars"] < min_stars:
            continue
        if max_price and h["price_per_night"] > max_price:
            continue

        results.append(
            {
                "hotel_id": h["hotel_id"],
                "name": h["name"],
                "stars": h["stars"],
                "price_per_night": h["price_per_night"],
                "amenities": h["amenities"],
            }
        )

    if not results:
        return {"message": "No suitable hotels found.", "hotels": []}

    results.sort(key=lambda x: (-x["stars"], x["price_per_night"]))

    return {
        "message": f"{len(results)} hotels found.",
        "hotels": results,
    }
