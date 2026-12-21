
from app.database import engine, SessionLocal, Base
from app.models import Campaign


def initialize_database():
    print("Connecting to BidShield PostgreSQL...")

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        existing_campaign = db.query(Campaign).filter_by(
            campaign_id="campaign_001"
        ).first()

        if not existing_campaign:
            campaign = Campaign(
                campaign_id="campaign_001",
                campaign_name="Demo Advertising Campaign",
                budget=1000,
                duration_hours=10
            )

            db.add(campaign)
            db.commit()

        print("Database tables created successfully!")
        print("Demo campaign is ready!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    initialize_database()
