
def monitor_campaign_budget(
    events,
    campaign_budget,
    elapsed_hours,
    campaign_duration_hours,
    tolerance=1.2
):
    """
    Monitor campaign spending against expected
    budget consumption over time.
    """

    if campaign_budget <= 0:
        raise ValueError("Campaign budget must be positive")

    if campaign_duration_hours <= 0:
        raise ValueError("Campaign duration must be positive")

    if not 0 <= elapsed_hours <= campaign_duration_hours:
        raise ValueError("Elapsed hours must be within campaign duration")

    total_spent = sum(
        float(event.get("cost", 0))
        for event in events
    )

    expected_spend = (
        campaign_budget *
        elapsed_hours /
        campaign_duration_hours
    )

    budget_remaining = campaign_budget - total_spent

    if total_spent > campaign_budget:
        status = "OVER_BUDGET"

    elif total_spent > expected_spend * tolerance:
        status = "SPENDING_TOO_FAST"

    else:
        status = "HEALTHY"

    return {
        "campaign_budget": round(campaign_budget, 2),
        "total_spent": round(total_spent, 2),
        "budget_remaining": round(budget_remaining, 2),
        "expected_spend": round(expected_spend, 2),
        "status": status
    }
