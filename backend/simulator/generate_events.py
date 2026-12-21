
import random
import uuid
import json
from datetime import datetime, timezone



def generate_ad_event(suspicious=False):
    """Generate one simulated advertising event."""

    if suspicious:
        event_type = "click"
        user_id = "bot_user_001"
        ip_address = "192.168.1.100"
    else:
        event_type = random.choices(
            ["impression", "click", "conversion"],
            weights=[70, 25, 5]
        )[0]

        user_id = f"user_{random.randint(1, 100)}"
        ip_address = f"192.168.1.{random.randint(1, 254)}"

    # Illustrative advertising costs
    event_cost = {
        "impression": 0.002,
        "click": 0.05,
        "conversion": 0.0
    }[event_type]

    event = {
        "event_id": str(uuid.uuid4()),
        "campaign_id": "campaign_001",
        "event_type": event_type,
        "user_id": user_id,
        "ip_address": ip_address,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "suspicious": suspicious,
        "cost": event_cost
    }

    return event



def generate_events(total=100):
    events = []

    for i in range(total):
        # Generate mostly normal traffic.
        # Every fifth event in this section is suspicious.
        suspicious = i >= 80

        events.append(generate_ad_event(suspicious))

    return events


if __name__ == "__main__":
    events = generate_events(100)

    with open("sample_events.json", "w") as file:
        json.dump(events, file, indent=4)

    print(f"Generated {len(events)} advertising events.")

    suspicious_count = sum(
        1 for event in events if event["suspicious"]
    )

    print(f"Normal events: {len(events) - suspicious_count}")
    print(f"Suspicious events: {suspicious_count}")
    print("Saved events to sample_events.json")
