from flask import Flask, jsonify

from app.common.logger import get_logger
from app.producer.config import PRODUCER_HOST, PRODUCER_PORT
from app.producer.event_generator import generate_food_event

app = Flask(__name__)
logger = get_logger("producer")


@app.route("/", methods=["GET"])
def health():
    return {"status": "producer is running"}, 200


# producer/main.py is an API-oriented producer entrypoint built with Flask
# that supports single-event generation per request,
# which is closer to how I would expose event production as a service in a cloud deployment.
@app.route("/generate", methods=["GET", "POST"])
def generate():
    events = generate_food_event()  # alternative producer
    logger.info(f"Generated {len(events)} food events")
    return jsonify(events), 200


if __name__ == "__main__":
    app.run(host=PRODUCER_HOST, port=PRODUCER_PORT, debug=True)
