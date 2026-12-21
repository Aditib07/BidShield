
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.database import SessionLocal
from app.models import AdEvent, Campaign, TrafficAlert

from detection.traffic_detector import detect_suspicious_traffic
from detection.budget_monitor import monitor_campaign_budget
from ai.gemini_explainer import explain_suspicious_traffic

app = FastAPI(
    title="BidShield API",
    description="Intelligent Ad Traffic Quality and Budget Protection System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://bidshield-sigma.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Welcome to BidShield API",
        "status": "running"
    }

@app.get("/events")
def get_events():
    db = SessionLocal()

    try:
        events = db.query(AdEvent).all()

        event_data = []

        for event in events:
            event_data.append({
                "event_id": event.event_id,
                "campaign_id": event.campaign_id,
                "event_type": event.event_type,
                "user_id": event.user_id,
                "ip_address": event.ip_address,
                "timestamp": event.timestamp.isoformat(),
                "cost": float(event.cost)
            })

        return {
            "total_events": len(event_data),
            "events": event_data
        }

    finally:
        db.close()


@app.get("/traffic-analysis")
def traffic_analysis():
    db = SessionLocal()

    try:
        events = db.query(AdEvent).all()

        event_data = [
            {
                "event_type": event.event_type,
                "user_id": event.user_id,
                "ip_address": event.ip_address,
                "timestamp": event.timestamp.isoformat() if event.timestamp else None
            }
            for event in events
        ]

        alerts = detect_suspicious_traffic(event_data)
        saved_alerts = 0

        for alert in alerts:
            existing_alert = db.query(TrafficAlert).filter_by(
                campaign_id="campaign_001",
                user_id=alert["user_id"],
                ip_address=alert["ip_address"],
                click_count=alert["click_count"],
                reason=alert["reason"]
            ).first()

            if not existing_alert:
                new_alert = TrafficAlert(
                    campaign_id="campaign_001",
                    user_id=alert["user_id"],
                    ip_address=alert["ip_address"],
                    click_count=alert["click_count"],
                    reason=alert["reason"]
                )

                db.add(new_alert)
                saved_alerts += 1

        db.commit()

        return {
            "total_events": len(event_data),
            "suspicious_activities": len(alerts),
            "alerts_saved": saved_alerts,
            "alerts": alerts
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

@app.get("/budget-analysis")
def budget_analysis(
    elapsed_hours: float = Query(default=5, ge=0)
):
    db = SessionLocal()

    try:
        campaign = db.query(Campaign).filter_by(
            campaign_id="campaign_001"
        ).first()

        if not campaign:
            raise HTTPException(
                status_code=404,
                detail="Campaign not found"
            )

        if elapsed_hours > campaign.duration_hours:
            raise HTTPException(
                status_code=400,
                detail="Elapsed hours exceed campaign duration"
            )

        events = db.query(AdEvent).filter_by(
            campaign_id=campaign.campaign_id
        ).all()

        event_data = [
            {"cost": float(event.cost)}
            for event in events
        ]

        return monitor_campaign_budget(
            event_data,
            campaign_budget=float(campaign.budget),
            elapsed_hours=elapsed_hours,
            campaign_duration_hours=campaign.duration_hours
        )

    finally:
        db.close()

@app.get("/alerts")
def get_alerts():
    db = SessionLocal()

    try:
        alerts = db.query(TrafficAlert).order_by(
            TrafficAlert.created_at.desc()
        ).all()

        alert_data = []

        for alert in alerts:
            alert_data.append({
                "alert_id": alert.alert_id,
                "campaign_id": alert.campaign_id,
                "user_id": alert.user_id,
                "ip_address": alert.ip_address,
                "click_count": alert.click_count,
                "reason": alert.reason,
                "created_at": (
                    alert.created_at.isoformat()
                    if alert.created_at else None
                )
            })

        return {
            "total_alerts": len(alert_data),
            "alerts": alert_data
        }

    finally:
        db.close()

@app.get("/ai-explanation/{alert_id}")
def get_ai_explanation(alert_id: int):
    db = SessionLocal()

    try:
        alert = db.query(TrafficAlert).filter_by(
            alert_id=alert_id
        ).first()

        if not alert:
            raise HTTPException(
                status_code=404,
                detail="Alert not found"
            )

        explanation = explain_suspicious_traffic(
            user_id=alert.user_id,
            ip_address=alert.ip_address,
            click_count=alert.click_count,
            reason=alert.reason
        )

        return {
            "alert_id": alert.alert_id,
            "user_id": alert.user_id,
            "ip_address": alert.ip_address,
            "click_count": alert.click_count,
            "ai_explanation": explanation
        }

    finally:
        db.close()