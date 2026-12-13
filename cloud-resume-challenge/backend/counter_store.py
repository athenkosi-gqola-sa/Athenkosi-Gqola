"""Small, testable Cosmos DB visitor-counter operation."""


def _status_code(error):
    return getattr(error, "status_code", None)


def increment_counter(container):
    """Atomically increment the single counter document and return its value."""
    item_id = "visitor-counter"
    partition_key = "resume"

    try:
        result = container.patch_item(
            item=item_id,
            partition_key=partition_key,
            patch_operations=[{"op": "incr", "path": "/count", "value": 1}],
        )
        return int(result["count"])
    except Exception as error:
        if _status_code(error) != 404:
            raise

    initial_document = {
        "id": item_id,
        "partitionKey": partition_key,
        "count": 0,
    }

    try:
        container.create_item(body=initial_document)
    except Exception as error:
        # Another first-time request may have created the document concurrently.
        if _status_code(error) != 409:
            raise

    result = container.patch_item(
        item=item_id,
        partition_key=partition_key,
        patch_operations=[{"op": "incr", "path": "/count", "value": 1}],
    )
    return int(result["count"])
