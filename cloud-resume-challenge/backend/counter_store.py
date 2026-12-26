"""Small, testable DynamoDB visitor-counter operation."""


def increment_counter(table):
    """Atomically increment the visitor counter and return its new value.

    DynamoDB's ADD update operation creates the numeric attribute when it
    does not yet exist, so first-time and concurrent requests are safe.
    """
    result = table.update_item(
        Key={"id": "visitor-counter"},
        UpdateExpression="ADD #count :increment",
        ExpressionAttributeNames={"#count": "count"},
        ExpressionAttributeValues={":increment": 1},
        ReturnValues="UPDATED_NEW",
    )
    return int(result["Attributes"]["count"])
