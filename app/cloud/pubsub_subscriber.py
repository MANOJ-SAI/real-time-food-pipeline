import json

from google.cloud import pubsub_v1

from app.common.logger import get_logger
from app.config import (
    GCP_PROJECT_ID,
    PUBSUB_SUBSCRIPTION_ID,
)
from app.processor.processor import process_event
from app.processor.scd_lookup import load_recipe_scd

logger = get_logger("PubSub Subscriber")


# Starts a Pub/Sub pull subscriber that continuously consumes food events
# and sends them into the existing processing pipeline (bronze -> silver).
def start_subscriber():
    subscriber = pubsub_v1.SubscriberClient()
    subscription_path = subscriber.subscription_path(
        GCP_PROJECT_ID,
        PUBSUB_SUBSCRIPTION_ID
    )

    logger.info(f"Subscriber listening on {subscription_path}")

    recipe_df = load_recipe_scd()

    def callback(message: pubsub_v1.subscriber.message.Message):
        try:
            payload = message.data.decode("utf-8")
            event = json.loads(payload)

            batch_id = event.get("batch_id")
            logger.info(f"Received Pub/Sub message batch_id={batch_id}")

            result = process_event(event, recipe_df)

            logger.info(
                f"Processed Pub/Sub message batch_id={batch_id} status={result['status']}"
            )

            message.ack()

        except Exception as e:
            logger.exception(f"Subscriber processing failed: {e}")
            # Acknowledge avoiding endless retry for malformed payloads in local demo
            message.ack()

    streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
    logger.info("Pub/Sub subscriber started and waiting for messages...")

    try:
        streaming_pull_future.result()
    except KeyboardInterrupt:
        logger.info("Stopping subscriber...")
        streaming_pull_future.cancel()
        subscriber.close()
        logger.info("Subscriber stopped")


if __name__ == "__main__":
    start_subscriber()
