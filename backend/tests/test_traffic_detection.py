
from datetime import datetime, timedelta, timezone

from detection.traffic_detector import detect_suspicious_traffic


def create_click(user, ip, minutes_after=0):
    return {
        "event_type": "click",
        "user_id": user,
        "ip_address": ip,
        "timestamp": (
            datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc)
            + timedelta(minutes=minutes_after)
        ).isoformat()
    }


def test_detects_repeated_clicks():
    events = [
        create_click("user_1", "10.0.0.1", i / 10)
        for i in range(15)
    ]

    alerts = detect_suspicious_traffic(events)

    assert len(alerts) == 1
    assert alerts[0]["click_count"] == 15


def test_normal_click_activity():
    events = [
        create_click("user_2", "10.0.0.2", i)
        for i in range(3)
    ]

    alerts = detect_suspicious_traffic(events)

    assert len(alerts) == 0


def test_different_users_are_counted_separately():
    events = [
        create_click("user_1", "10.0.0.1", i / 10)
        for i in range(6)
    ]

    events += [
        create_click("user_2", "10.0.0.2", i / 10)
        for i in range(6)
    ]

    alerts = detect_suspicious_traffic(events)

    assert len(alerts) == 0


def test_clicks_outside_window_not_combined():
    events = [
        create_click("user_3", "10.0.0.3", 0),
        create_click("user_3", "10.0.0.3", 10)
    ]

    alerts = detect_suspicious_traffic(events)

    assert len(alerts) == 0
