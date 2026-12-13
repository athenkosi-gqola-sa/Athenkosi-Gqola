import json
import logging
import os
from functools import lru_cache

import azure.functions as func
from azure.cosmos import CosmosClient

from counter_store import increment_counter

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@lru_cache(maxsize=1)
def get_container():
    connection_string = os.environ["COSMOS_DB_CONNECTION_STRING"]
    database_name = os.getenv("COSMOS_DB_DATABASE", "resume")
    container_name = os.getenv("COSMOS_DB_CONTAINER", "visitorCounts")
    client = CosmosClient.from_connection_string(connection_string)
    return client.get_database_client(database_name).get_container_client(container_name)


@app.route(route="visitor-count", methods=["GET", "OPTIONS"], auth_level=func.AuthLevel.ANONYMOUS)
def visitor_count(req: func.HttpRequest) -> func.HttpResponse:
    origin = req.headers.get("Origin", "")
    allowed_origin = os.getenv("ALLOWED_ORIGIN", "").rstrip("/")
    headers = {
        "Cache-Control": "no-store",
        "Vary": "Origin",
        "Access-Control-Allow-Methods": "GET, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }

    if allowed_origin and origin.rstrip("/") == allowed_origin:
        headers["Access-Control-Allow-Origin"] = allowed_origin

    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=headers)

    if allowed_origin and origin and origin.rstrip("/") != allowed_origin:
        return func.HttpResponse("Origin not allowed.", status_code=403, headers=headers)

    try:
        count = increment_counter(get_container())
        headers["Content-Type"] = "application/json"
        return func.HttpResponse(
            body=json.dumps({"count": count}),
            status_code=200,
            headers=headers,
        )
    except Exception:
        logging.exception("Visitor counter request failed.")
        return func.HttpResponse(
            body=json.dumps({"error": "Visitor counter is temporarily unavailable."}),
            status_code=503,
            headers={**headers, "Content-Type": "application/json"},
        )
