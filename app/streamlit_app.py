import streamlit as st
from datetime import datetime, timedelta, date
import sys
from pathlib import Path

# -------------------------------------------------
# Ensure project root is in Python path
# -------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

# -------------------------------------------------
# Import tools
# -------------------------------------------------
from tools.flight_tool import search_flights
from tools.hotel_tool import recommend_hotels
from tools.places_tool import discover_places
from tools.weather_tool import lookup_weather
from tools.budget_tool import estimate_budget

# -------------------------------------------------
# CONSTANTS
# -------------------------------------------------
MAX_FORECAST_DAYS = 14

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="AI Travel Planner",
    layout="wide",
)

# -------------------------------------------------
# HEADER
# -------------------------------------------------
st.markdown(
    "<h1 style='color:#00f5ff;'>AGENTIC AI – Travel Planning Assistant</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='color:#aaaaaa;'>Select trip details from the sidebar and click <b>Generate Trip Plan</b>.</p>",
    unsafe_allow_html=True
)
st.divider()

# -------------------------------------------------
# SIDEBAR INPUTS
# -------------------------------------------------
st.sidebar.header("✈️ Trip Details")

origin = st.sidebar.selectbox(
    "Origin City",
    ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Goa"]
)

destination = st.sidebar.selectbox(
    "Destination City",
    ["Goa", "Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai"]
)

today = date.today()

start_date = st.sidebar.date_input(
    "Start Date",
    today,
    min_value=today,
    max_value=today + timedelta(days=MAX_FORECAST_DAYS),
)

num_days = st.sidebar.slider(
    "Number of Days",
    min_value=3,
    max_value=7,
    value=3
)

preferences = st.sidebar.text_area(
    "Preferences",
    "Relaxed trip with sightseeing and good hotels"
)

generate = st.sidebar.button("🚀 Generate Trip Plan")

# -------------------------------------------------
# MAIN GUARD
# -------------------------------------------------
if not generate:
    st.info("⬅️ Fill the details in the sidebar and click **Generate Trip Plan**")
    st.stop()

# -------------------------------------------------
# COMPUTE & CLAMP DATES
# -------------------------------------------------
end_date = start_date + timedelta(days=num_days - 1)
max_allowed = today + timedelta(days=MAX_FORECAST_DAYS)

if end_date > max_allowed:
    end_date = max_allowed

# -------------------------------------------------
# TRIP HEADER
# -------------------------------------------------
st.subheader(f"Your {num_days}-Day Trip to {destination}")
st.caption(f"{start_date.strftime('%b %d')} – {end_date.strftime('%b %d')}")

# -------------------------------------------------
# FLIGHTS
# -------------------------------------------------
flights = search_flights.invoke({
    "origin": origin,
    "destination": destination
}) or []

selected_flight = flights[0] if flights else None

# -------------------------------------------------
# HOTELS
# -------------------------------------------------
hotel_result = recommend_hotels.invoke({
    "city": destination
}) or {}

hotels = hotel_result.get("hotels", [])
selected_hotel = hotels[0] if hotels else None

# -------------------------------------------------
# PLACES
# -------------------------------------------------
places_result = discover_places.invoke({
    "city": destination
}) or {}

places = places_result.get("places", [])

# HARD SAFETY CHECK
if not isinstance(places, list):
    places = []

#--------------------------------------------------
CITY_COORDS = {
    "Delhi": {"lat": 28.6139, "lon": 77.2090},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867},
    "Chennai": {"lat": 13.0827, "lon": 80.2707},
    "Goa": {"lat": 15.2993, "lon": 74.1240},
}


def ai_weather_fallback(city: str, num_days: int):
    """
    AI-based weather estimation using seasonal averages.
    """
    seasonal_avg = {
        "Delhi": 25,
        "Mumbai": 28,
        "Bangalore": 24,
        "Hyderabad": 27,
        "Chennai": 29,
        "Goa": 30,
    }

    base_temp = seasonal_avg.get(city, 26)
    return [base_temp + (i % 2) for i in range(num_days)]

# -------------------------------------------------
# WEATHER (SAFE)
# -------------------------------------------------
coords = CITY_COORDS.get(destination)

weather = {}
if coords:
    weather = lookup_weather.invoke({
        "latitude": coords["lat"],
        "longitude": coords["lon"],
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
    }) or {}

# -------------------------------------------------
# BUDGET
# -------------------------------------------------
flight_price = selected_flight["price"] if selected_flight else 0
hotel_price = selected_hotel["price_per_night"] if selected_hotel else 0

budget = estimate_budget.invoke({
    "flight_price": flight_price,
    "hotel_price_per_night": hotel_price,
    "num_nights": num_days
})

# -------------------------------------------------
# SUMMARY
# -------------------------------------------------
st.markdown(f"### 💰 Estimated Total Budget: ₹{budget['total_cost']}")

col1, col2 = st.columns(2)

# -------------------------------------------------
# FLIGHT CARD
# -------------------------------------------------
with col1:
    st.markdown("### ✈️ Flight Selected")
    if selected_flight:
        st.write(f"**{selected_flight['airline']}** – ₹{selected_flight['price']}")
        if "note" in selected_flight:
            st.warning(selected_flight["note"])
    else:
        st.write("No flight available")

# -------------------------------------------------
# HOTEL CARD
# -------------------------------------------------
with col2:
    st.markdown("### 🏨 Hotel Booked")
    if selected_hotel:
        st.write(
            f"**{selected_hotel['name']}** "
            f"({selected_hotel['stars']}⭐) – ₹{selected_hotel['price_per_night']}/night"
        )
    else:
        st.write("No hotel available")

# -------------------------------------------------
# WEATHER DISPLAY (ERROR-AWARE)
# -------------------------------------------------
st.markdown("### 🌤 Weather Forecast")

temps = []

# Try real API weather
if "daily" in weather and "temperature_2m_max" in weather["daily"]:
    temps = weather["daily"]["temperature_2m_max"][:num_days]

# AI fallback
if not temps:
    st.info("Using AI-based estimated weather due to API limitations.")
    temps = ai_weather_fallback(destination, num_days)

# Display
for i, temp in enumerate(temps):
    st.write(f"Day {i + 1}: {temp}°C")

# -------------------------------------------------
# ITINERARY
# -------------------------------------------------
st.markdown("### 📅 Day-wise Itinerary")

for day in range(1, num_days + 1):
    st.subheader(f"Day {day}")

    start_idx = (day - 1) * 2
    end_idx = start_idx + 2

    if isinstance(places, list) and len(places) > start_idx:
        day_places = places[start_idx:end_idx]
        for p in day_places:
            st.write(
                f"- {p.get('name', 'Local attraction')} "
                f"({p.get('type', 'Sightseeing')})"
            )
    else:
        st.write("Relax, explore locally, or enjoy leisure time.")


# -------------------------------------------------
# COST BREAKDOWN
# -------------------------------------------------
st.markdown("### 🧾 Budget Breakdown")
st.write(f"Flight: ₹{budget['flight_cost']}")
st.write(f"Hotel: ₹{budget['hotel_cost']}")
st.write(f"Daily Expenses: ₹{budget['daily_expenses']}")
st.markdown(f"**Total Cost: ₹{budget['total_cost']}**")
