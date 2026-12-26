import unittest

from counter_store import increment_counter


class FakeTable:
    def __init__(self, count=0):
        self.count = count
        self.calls = 0

    def update_item(
        self,
        Key,
        UpdateExpression,
        ExpressionAttributeNames,
        ExpressionAttributeValues,
        ReturnValues,
    ):
        self.assertions = (
            Key,
            UpdateExpression,
            ExpressionAttributeNames,
            ExpressionAttributeValues,
            ReturnValues,
        )
        self.count += ExpressionAttributeValues[":increment"]
        self.calls += 1
        return {"Attributes": {"count": self.count}}


class CounterStoreTests(unittest.TestCase):
    def test_increments_existing_counter(self):
        table = FakeTable(count=7)
        self.assertEqual(increment_counter(table), 8)
        self.assertEqual(table.count, 8)
        self.assertEqual(table.calls, 1)

    def test_creates_counter_on_first_atomic_update(self):
        table = FakeTable()
        self.assertEqual(increment_counter(table), 1)
        self.assertEqual(table.count, 1)
        self.assertEqual(table.calls, 1)

    def test_uses_atomic_add_update_and_expected_key(self):
        table = FakeTable()
        increment_counter(table)
        key, expression, names, values, return_values = table.assertions
        self.assertEqual(key, {"id": "visitor-counter"})
        self.assertEqual(expression, "ADD #count :increment")
        self.assertEqual(names, {"#count": "count"})
        self.assertEqual(values, {":increment": 1})
        self.assertEqual(return_values, "UPDATED_NEW")

    def test_returns_integer_count(self):
        table = FakeTable(count=10)
        result = increment_counter(table)
        self.assertIsInstance(result, int)
        self.assertEqual(result, 11)


if __name__ == "__main__":
    unittest.main()
