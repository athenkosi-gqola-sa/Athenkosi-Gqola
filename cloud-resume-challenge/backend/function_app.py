import json
import logging
import os
from functools import lru_cache

import boto3

from counter_store import increment_counter


@lru_cache(maxsize=1)
def get_table():
    """Create and cache the DynamoDB table resource for this Lambda runtime."""
    dynamodb = boto3.resource("dynamodb")
    return dynamodb.Table(os.environ["DDB_TABLE_NAME"])


def lambda_handler(event, context):
    """Handle API Gateway HTTP API v2 requests for the visitor counter."""
    request_context = event.get("requestContext", {})
    method = request_context.get("http", {}).get("method", "GET").upper()
    request_headers = {
        key.lower(): value for key, value in (event.get("headers") or {}).items()
    }
    origin = request_headers.get("origin", "")
    allowed_origin = os.getenv("ALLOWED_ORIGIN", "*").rstrip("/")

    headers = {
        "Cache-Control": "no-store",
        "Vary": "Origin",
        "Access-Control-Allow-Methods": "GET, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
        "Content-Type": "application/json",
    }

    if allowed_origin == "*" or (
        origin and origin.rstrip("/") == allowed_origin
    ):
        headers["Access-Control-Allow-Origin"] = (
            "*" if allowed_origin == "*" else allowed_origin
        )

    if method == "OPTIONS":
        return {"statusCode": 204, "headers": headers, "body": ""}

    if method != "GET":
        return {
            "statusCode": 405,
            "headers": headers,
            "body": json.dumps({"error": "Method not allowed."}),
        }

    if allowed_origin != "*" and origin and origin.rstrip("/") != allowed_origin:
        return {
            "statusCode": 403,
            "headers": headers,
            "body": json.dumps({"error": "Origin not allowed."}),
        }

    try:
        count = increment_counter(get_table())
        return {
            "statusCode": 200,
            "headers": headers,
            "body": json.dumps({"count": count}),
        }
    except Exception:
        logging.exception("Visitor counter request failed.")
        return {
            "statusCode": 503,
            "headers": headers,
            "body": json.dumps(
                {"error": "Visitor counter is temporarily unavailable."}
            ),
        }
