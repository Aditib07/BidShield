
import json
from pathlib import Path
from datetime import datetime
from decimal import Decimal

from app.database import SessionLocal
from app.models import AdEvent


def save_events_to_database():

    file_path = Path(__file__).resolve().parent / "sample_events.json"

    with open(file_path, "r") as file:
        events = json.load(file)

    db = SessionLocal()

    saved_count = 0
    skipped_count = 0

    try:
        for event in events:

            # Avoid inserting duplicate event IDs.
            existing_event = db.get(
                AdEvent,
                event["event_id"]
            )

            if existing_event:
                skipped_count += 1
                continue

            ad_event = AdEvent(
                event_id=event["event_id"],
                campaign_id=event["campaign_id"],
                event_type=event["event_type"],
                user_id=event["user_id"],
                ip_address=event["ip_address"],
                timestamp=datetime.fromisoformat(
                    event["timestamp"]
                ),
                cost=Decimal(str(event.get("cost", 0)))
            )

            db.add(ad_event)
            saved_count += 1

        db.commit()

        print("BIDSHIELD DATABASE EVENT IMPORT")
        print("-" * 40)
        print(f"Events read: {len(events)}")
        print(f"Events saved: {saved_count}")
        print(f"Duplicates skipped: {skipped_count}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    save_events_to_database()
