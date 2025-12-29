# main.py
from agents.itinerary_agent import plan_trip

def main():
    print("=== AI Travel Planner (CLI) ===")
    origin = input("Origin city: ")
    destination = input("Destination city: ")
    start_date = input("Start date (YYYY-MM-DD): ")
    num_days = int(input("Number of days (3–7): "))
    user_query = input("Describe your preferences: ")

    res = plan_trip(
        user_query=user_query,
        origin=origin,
        destination=destination,
        start_date=start_date,
        num_days=num_days,
    )
    print("\n--- AGENT RESPONSE ---\n")
    print(res.get("output", ""))


if __name__ == "__main__":
    main()
