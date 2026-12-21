
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Numeric,
    ForeignKey
)
from sqlalchemy.sql import func

from app.database import Base


class Campaign(Base):
    __tablename__ = "campaigns"

    campaign_id = Column(String(50), primary_key=True)
    campaign_name = Column(String(100), nullable=False)
    budget = Column(Numeric(12, 2), nullable=False)
    duration_hours = Column(Integer, nullable=False)


class AdEvent(Base):
    __tablename__ = "ad_events"

    event_id = Column(String(100), primary_key=True)
    campaign_id = Column(
        String(50),
        ForeignKey("campaigns.campaign_id"),
        nullable=False
    )
    event_type = Column(String(30), nullable=False)
    user_id = Column(String(100), nullable=False)
    ip_address = Column(String(45), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    cost = Column(Numeric(12, 4), default=0)


class TrafficAlert(Base):
    __tablename__ = "traffic_alerts"

    alert_id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(
        String(50),
        ForeignKey("campaigns.campaign_id"),
        nullable=False
    )
    user_id = Column(String(100), nullable=False)
    ip_address = Column(String(45), nullable=False)
    click_count = Column(Integer, nullable=False)
    reason = Column(String(255), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
