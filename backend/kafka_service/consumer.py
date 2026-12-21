
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from collections import defaultdict, deque

from kafka import KafkaConsumer

from app.database import SessionLocal
from app.models import AdEvent, TrafficAlert


CLICK_THRESHOLD = 10
WINDOW_MINUTES = 5


def consume_events():

    consumer = KafkaConsumer(
        "ad-events",
        bootstrap_servers=["localhost:9092"],
        group_id="bidshield-event-consumer-v2",
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        value_deserializer=lambda data: json.loads(data.decode("utf-8"))
    )

    print("BidShield Real-Time Consumer started...")

    click_activity = defaultdict(deque)
    alerted_users = set()

    processed = 0
    alerts_created = 0

    db = SessionLocal()

    try:
        for message in consumer:

            event = message.value

            existing = db.get(AdEvent, event["event_id"])

            if existing:
                consumer.commit()
                continue

            event_time = datetime.fromisoformat(
                event["timestamp"].replace("Z", "+00:00")
            )

            if event_time.tzinfo is None:
                event_time = event_time.replace(tzinfo=timezone.utc)

            ad_event = AdEvent(
                event_id=event["event_id"],
                campaign_id=event["campaign_id"],
                event_type=event["event_type"],
                user_id=event["user_id"],
                ip_address=event["ip_address"],
                timestamp=event_time,
                cost=Decimal(str(event.get("cost", 0)))
            )

            db.add(ad_event)

            if event["event_type"] == "click":

                key = (
                    event["user_id"],
                    event["ip_address"]
                )

                activity = click_activity[key]

                cutoff = event_time - timedelta(
                    minutes=WINDOW_MINUTES
                )

                while activity and activity[0] < cutoff:
                    activity.popleft()

                activity.append(event_time)

                if (
                    len(activity) >= CLICK_THRESHOLD
                    and key not in alerted_users
                ):

                    alert = TrafficAlert(
                        campaign_id=event["campaign_id"],
                        user_id=event["user_id"],
                        ip_address=event["ip_address"],
                        click_count=len(activity),
                        reason=(
                            "Repeated clicks detected within "
                            f"{WINDOW_MINUTES} minutes"
                        )
                    )

                    db.add(alert)
                    alerted_users.add(key)
                    alerts_created += 1

                    print(
                        f"ALERT: Suspicious traffic detected | "
                        f"User: {event['user_id']} | "
                        f"Clicks: {len(activity)}"
                    )

            db.commit()
            consumer.commit()

            processed += 1

            print(
                f"Processed event {processed} | "
                f"Type: {event['event_type']}"
            )

        print("\nBIDSHIELD STREAM PROCESSING SUMMARY")
        print("-" * 40)
        print(f"New events processed: {processed}")
        print(f"Traffic alerts created: {alerts_created}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
        consumer.close()


if __name__ == "__main__":
    consume_events()
