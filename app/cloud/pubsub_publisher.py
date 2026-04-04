import json

from google.cloud import pubsub_v1

from app.common.logger import get_logger
from app.config import GCP_PROJECT_ID, PUBSUB_TOPIC_ID

logger = get_logger("PubSub Publisher")

# Create a publisher client once (reusable)
publisher = pubsub_v1.PublisherClient()


def get_topic_path() -> str:
    return publisher.topic_path(GCP_PROJECT_ID, PUBSUB_TOPIC_ID)


# publish single food event
def publish_event(event: dict) -> str:
    topic_path = get_topic_path()

    # Convert event dict to JSON bytes
    message_data = json.dumps(event).encode("utf-8")

    future = publisher.publish(topic_path, message_data)
    message_id = future.result()

    logger.info(
        f"Published event to Pub/Sub topic={PUBSUB_TOPIC_ID} message_id={message_id}"
    )

    return message_id
