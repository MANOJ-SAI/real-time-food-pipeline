from flask import Flask,jsonify
from app.producer.event_generator import generate_food_events
from app.common.logger import get_logger
from app.producer.config import PRODUCER_HOST, PRODUCER_PORT

app = Flask(__name__)
logger = get_logger("producer")

@app.route("/",methods=["GET"])
def health():
    return {"status":"producer is running"},200

@app.route("/generate",methods=["GET","POST"])
def generate():
    events = generate_food_events()
    logger.info(f"Generated {len(events)} food events")
    return jsonify(events),200

if __name__ == "__main__":
    app.run(host=PRODUCER_HOST,port=PRODUCER_PORT,debug=True)