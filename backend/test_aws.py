from aws_integration import send_prediction_to_aws

prediction = {
    "prediction_id": "FOG_FLASK_001",
    "train_number": "12002",
    "from_station": "Delhi",
    "to_station": "Kanpur",
    "predicted_delay": 12,
    "risk": "LOW",
    "prediction_type": "FLASK_INTEGRATION_TEST"
}

result = send_prediction_to_aws(prediction)

print("AWS RESPONSE:")
print(result)