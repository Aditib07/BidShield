
import json
import time

from kafka import KafkaProducer
from kafka.errors import KafkaError

from simulator.generate_events import generate_ad_event


def create_producer():
    return KafkaProducer(
        bootstrap_servers=["localhost:9092"],
        value_serializer=lambda event: json.dumps(event).encode("utf-8"),
        retries=5,
        request_timeout_ms=10000
    )


def stream_events(total=100):
    producer = create_producer()

    try:
        print("BidShield Kafka Producer started...")

        for i in range(total):
            suspicious = i >= int(total * 0.8)
            event = generate_ad_event(suspicious=suspicious)

            future = producer.send("ad-events", value=event)
            metadata = future.get(timeout=10)

            print(
                f"Event {i + 1}/{total} sent | "
                f"Type: {event['event_type']} | "
                f"Partition: {metadata.partition} | "
                f"Offset: {metadata.offset}"
            )

            time.sleep(0.05)

        producer.flush()
        print(f"\nSuccessfully streamed {total} events to Kafka.")

    except KafkaError as error:
        print(f"Kafka error: {error}")
        raise

    finally:
        producer.close()


if __name__ == "__main__":
    stream_events(total=100)
