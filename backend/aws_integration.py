import boto3
import json
import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
FUNCTION_NAME = os.getenv(
    "LAMBDA_FUNCTION_NAME"
)

lambda_client = boto3.client(
    "lambda",
    region_name=AWS_REGION
)


def send_prediction_to_aws(prediction):

    response = lambda_client.invoke(
        FunctionName=FUNCTION_NAME,
        InvocationType="RequestResponse",
        Payload=json.dumps(prediction).encode("utf-8")
    )

    result = json.loads(
        response["Payload"].read()
    )

    if response.get("FunctionError"):
        raise RuntimeError(result)

    return result