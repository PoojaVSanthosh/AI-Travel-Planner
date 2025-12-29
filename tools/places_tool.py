from typing import Dict, Any, List

from langchain_core.tools import tool

from utils.json_reader import load_json
from utils.data_validation import ensure_keys


@tool("discover_places")
def discover_places(
    city: str,
    place_type: str | None = None,
    min_rating: float = 4.0,
) -> Dict[str, Any]:
    """
    Discover places of interest in a city.
    Optionally filter by place type and minimum rating.
    """

    places: List[dict] = load_json("data/places.json")

    places = ensure_keys(
        places,
        required_keys=[
            "place_id",
            "name",
            "city",
            "type",
            "rating",
        ],
    )

    results = []

    for p in places:
        if p["city"].lower() != city.lower():
            continue
        if place_type and p["type"].lower() != place_type.lower():
            continue
        if p["rating"] < min_rating:
            continue

        results.append(
            {
                "place_id": p["place_id"],
                "name": p["name"],
                "type": p["type"],
                "rating": p["rating"],
            }
        )

    if not results:
        return {"message": "No matching places found.", "places": []}

    results.sort(key=lambda x: -x["rating"])

    return {
        "message": f"{len(results)} places found.",
        "places": results,
    }
