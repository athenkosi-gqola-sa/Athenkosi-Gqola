import json
import os
import unittest
from unittest.mock import patch

from function_app import lambda_handler


class FakeTable:
    def __init__(self, count=0, error=None):
        self.count = count
        self.error = error

    def update_item(self, **kwargs):
        if self.error:
            raise self.error
        self.count += kwargs["ExpressionAttributeValues"][":increment"]
        return {"Attributes": {"count": self.count}}


class LambdaHandlerTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ, {"ALLOWED_ORIGIN": "https://resume.example.com"}
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def event(self, method="GET", origin="https://resume.example.com"):
        return {
            "requestContext": {"http": {"method": method}},
            "headers": {"origin": origin},
        }

    @patch("function_app.get_table")
    def test_get_returns_incremented_count_and_cors(self, get_table):
        get_table.return_value = FakeTable(count=6)
        response = lambda_handler(self.event(), None)
        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(json.loads(response["body"]), {"count": 7})
        self.assertEqual(
            response["headers"]["Access-Control-Allow-Origin"],
            "https://resume.example.com",
        )

    @patch("function_app.get_table")
    def test_options_returns_preflight_without_database_access(self, get_table):
        response = lambda_handler(self.event(method="OPTIONS"), None)
        self.assertEqual(response["statusCode"], 204)
        get_table.assert_not_called()

    @patch("function_app.get_table")
    def test_rejects_unapproved_origin(self, get_table):
        response = lambda_handler(
            self.event(origin="https://untrusted.example.org"), None
        )
        self.assertEqual(response["statusCode"], 403)
        get_table.assert_not_called()

    @patch("function_app.get_table")
    def test_rejects_unsupported_method(self, get_table):
        response = lambda_handler(self.event(method="POST"), None)
        self.assertEqual(response["statusCode"], 405)
        get_table.assert_not_called()

    @patch("function_app.get_table")
    def test_returns_service_unavailable_on_storage_error(self, get_table):
        get_table.return_value = FakeTable(error=RuntimeError("storage unavailable"))
        response = lambda_handler(self.event(), None)
        self.assertEqual(response["statusCode"], 503)
        self.assertIn("temporarily unavailable", response["body"])


if __name__ == "__main__":
    unittest.main()
