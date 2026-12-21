
import json
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from pathlib import Path


def detect_suspicious_traffic(events, threshold=10, window_minutes=5):
    """
    Detect repeated clicks from the same user and IP
    within a sliding time window.
    """

    click_activity = defaultdict(deque)

    # Group and sort click events by user and IP
    for event in events:
        if event["event_type"] != "click":
            continue

        timestamp = event.get("timestamp")

        if not timestamp:
            continue

        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)

        key = (event["user_id"], event["ip_address"])
        click_activity[key].append(timestamp)

    alerts = []

    for (user_id, ip_address), timestamps in click_activity.items():

        sorted_times = sorted(timestamps)
        window = deque()
        max_clicks = 0

        for current_time in sorted_times:
            cutoff = current_time - timedelta(minutes=window_minutes)

            while window and window[0] < cutoff:
                window.popleft()

            window.append(current_time)
            max_clicks = max(max_clicks, len(window))

        if max_clicks >= threshold:
            alerts.append({
                "user_id": user_id,
                "ip_address": ip_address,
                "click_count": max_clicks,
                "reason": (
                    f"Repeated clicks detected within "
                    f"{window_minutes} minutes"
                )
            })

    return alerts


if __name__ == "__main__":

    file_path = Path(__file__).resolve().parents[1] / "sample_events.json"

    with open(file_path, "r") as file:
        events = json.load(file)

    alerts = detect_suspicious_traffic(events)

    print("\nBIDSHIELD TRAFFIC DETECTION")
    print("-" * 40)
    print(f"Total events analysed: {len(events)}")
    print(f"Suspicious activity detected: {len(alerts)}")

    for alert in alerts:
        print("\nSuspicious Activity:")
        print(f"User ID: {alert['user_id']}")
        print(f"IP Address: {alert['ip_address']}")
        print(f"Click Count: {alert['click_count']}")
        print(f"Reason: {alert['reason']}")
