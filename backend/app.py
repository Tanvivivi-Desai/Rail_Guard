from aws_integration import send_prediction_to_aws

from flask import Flask, request, jsonify
from flask_cors import CORS

import joblib
import pandas as pd
import uuid
import logging

from pathlib import Path
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR.parent / "ml" / "fogmode_model.pkl"

model_bundle = joblib.load(MODEL_PATH)

model = model_bundle["model"]
risk_model = model_bundle["risk_model"]
features = model_bundle["features"]

print("FogMode ML models loaded successfully!")


def send_to_aws(event):
    try:
        result = send_prediction_to_aws(event)

        logging.info("AWS Lambda response: %s", result)

        if isinstance(result, dict) and result.get("statusCode") == 200:
            return {
                "status": "SUCCESS",
                "details": result
            }

        return {
            "status": "FAILED",
            "details": result
        }

    except Exception as error:
        logging.exception("AWS integration failed")

        return {
            "status": "FAILED",
            "details": str(error)
        }


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to FogMode API",
        "status": "Backend is running"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "ml_model": "loaded",
        "delay_prediction": "active",
        "risk_classification": "active",
        "aws_integration": "configured"
    })


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json(silent=True) or {}

        required_fields = [
            "train_number",
            "from_station",
            "to_station",
            "journey_date"
        ]

        missing = [
            field for field in required_fields
            if not data.get(field)
        ]

        if missing:
            return jsonify({
                "error": "Missing required fields",
                "fields": missing
            }), 400

        journey_date = datetime.strptime(
            data["journey_date"], "%Y-%m-%d"
        )

        hour = int(data.get("hour", 8))
        visibility = float(data.get("visibility_km", 2.0))
        previous_delay = float(data.get("previous_delay", 30))

        if not 0 <= hour <= 23:
            return jsonify({
                "error": "Hour must be between 0 and 23"
            }), 400

        if not 0.1 <= visibility <= 10:
            return jsonify({
                "error": "Visibility must be between 0.1 and 10 km"
            }), 400

        if not 0 <= previous_delay <= 1440:
            return jsonify({
                "error": "Invalid previous delay"
            }), 400

        input_data = pd.DataFrame([{
            "month": journey_date.month,
            "hour": hour,
            "visibility_km": visibility,
            "previous_delay": previous_delay
        }])[features]

        # Predict delay using regression
        predicted_delay = float(
            model.predict(input_data)[0]
        )

        predicted_delay = max(
            0, round(predicted_delay, 2)
        )

        # Independently classify risk using trained classifier
        risk = str(
            risk_model.predict(input_data)[0]
        )

        prediction_id = (
            f"FOG_ML_{uuid.uuid4().hex[:12].upper()}"
        )

        prediction_event = {
            "prediction_id": prediction_id,
            "train_number": str(data["train_number"]),
            "from_station": str(data["from_station"]),
            "to_station": str(data["to_station"]),
            "predicted_delay": predicted_delay,
            "risk": risk,
            "prediction_type": "AUTOMATIC_ML_PREDICTION"
        }

        aws_result = send_to_aws(prediction_event)

        return jsonify({
            "prediction_id": prediction_id,
            "train_number": data["train_number"],
            "from_station": data["from_station"],
            "to_station": data["to_station"],
            "journey_date": data["journey_date"],
            "predicted_delay_minutes": predicted_delay,
            "risk": risk,
            "prediction_type": "AUTOMATIC_ML_PREDICTION",
            "aws_status": aws_result["status"],
            "aws_response": aws_result["details"],
            "message": (
                f"Automatic ML prediction completed. "
                f"Predicted risk: {risk}"
            )
        })

    except ValueError:
        return jsonify({
            "error": "Invalid date or numerical input."
        }), 400

    except Exception as error:
        logging.exception("Prediction failed")

        return jsonify({
            "error": str(error)
        }), 500


@app.route("/connection-risk", methods=["POST"])
def connection_risk():
    try:
        data = request.get_json(silent=True) or {}

        required = [
            "arrival_time",
            "departure_time",
            "predicted_delay",
            "minimum_transfer"
        ]

        missing = [
            field for field in required
            if data.get(field) is None
        ]

        if missing:
            return jsonify({
                "error": "Missing fields",
                "fields": missing
            }), 400

        arrival = datetime.strptime(
            data["arrival_time"], "%H:%M"
        )

        departure = datetime.strptime(
            data["departure_time"], "%H:%M"
        )

        predicted_delay = float(data["predicted_delay"])
        minimum_transfer = float(data["minimum_transfer"])

        if not 0 <= predicted_delay <= 1440:
            return jsonify({
                "error": "Invalid predicted delay"
            }), 400

        if not 0 <= minimum_transfer <= 240:
            return jsonify({
                "error": "Invalid transfer time"
            }), 400

        if departure <= arrival:
            departure += timedelta(days=1)

        available_time = (
            departure - arrival
        ).total_seconds() / 60

        remaining_time = available_time - predicted_delay

        connection_safe = (
            remaining_time >= minimum_transfer
        )

        connection_status = (
            "LIKELY_SAFE" if connection_safe else "AT_RISK"
        )

        prediction_id = (
            f"FOG_CONNECTION_{uuid.uuid4().hex[:12].upper()}"
        )

        connection_event = {
            "prediction_id": prediction_id,
            "train_number": str(
                data.get("train_number", "UNKNOWN")
            ),
            "from_station": str(
                data.get("from_station", "UNKNOWN")
            ),
            "to_station": str(
                data.get("to_station", "UNKNOWN")
            ),
            "predicted_delay": predicted_delay,
            "risk": "LOW" if connection_safe else "HIGH",
            "prediction_type": "CONNECTION_SAFETY_ANALYSIS",
            "connection_status": connection_status,
            "available_transfer_minutes": available_time,
            "remaining_transfer_minutes": round(
                remaining_time, 2
            ),
            "minimum_transfer_minutes": minimum_transfer
        }

        aws_result = send_to_aws(connection_event)

        return jsonify({
            "prediction_id": prediction_id,
            "scheduled_transfer_minutes": available_time,
            "predicted_delay_minutes": predicted_delay,
            "remaining_transfer_minutes": round(
                remaining_time, 2
            ),
            "minimum_transfer_minutes": minimum_transfer,
            "connection_status": connection_status,
            "recommendation": (
                "Connection appears feasible based on the supplied assumptions."
                if connection_safe else
                "Connection is at risk. Check alternative services and official railway updates."
            ),
            "prediction_type": "CONNECTION_SAFETY_ANALYSIS",
            "aws_status": aws_result["status"],
            "aws_response": aws_result["details"]
        })

    except (ValueError, TypeError):
        return jsonify({
            "error": "Invalid time or numerical input."
        }), 400

    except Exception as error:
        logging.exception(
            "Connection risk calculation failed"
        )

        return jsonify({
            "error": str(error)
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)