from app.cloud.pubsub_publisher import publish_event
from app.producer.event_generator import generate_food_event

event = generate_food_event()
message_id = publish_event(event)

print("Published message_id =", message_id)