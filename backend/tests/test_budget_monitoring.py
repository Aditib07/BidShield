
from detection.budget_monitor import monitor_campaign_budget


def test_healthy_campaign_budget():
    events = [{"cost": 100}, {"cost": 150}]

    result = monitor_campaign_budget(
        events, 1000, 5, 10
    )

    assert result["status"] == "HEALTHY"
    assert result["total_spent"] == 250


def test_detects_fast_spending():
    events = [{"cost": 700}]

    result = monitor_campaign_budget(
        events, 1000, 5, 10
    )

    assert result["status"] == "SPENDING_TOO_FAST"


def test_detects_over_budget():
    events = [{"cost": 1200}]

    result = monitor_campaign_budget(
        events, 1000, 10, 10
    )

    assert result["status"] == "OVER_BUDGET"
    assert result["budget_remaining"] == -200
