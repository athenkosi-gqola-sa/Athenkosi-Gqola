import unittest

from counter_store import increment_counter


class CosmosError(Exception):
    def __init__(self, status_code):
        super().__init__(f"Cosmos status {status_code}")
        self.status_code = status_code


class FakeContainer:
    def __init__(self, exists=False, count=0):
        self.exists = exists
        self.count = count
        self.created = False

    def patch_item(self, item, partition_key, patch_operations):
        if not self.exists:
            raise CosmosError(404)
        self.count += patch_operations[0]["value"]
        return {"count": self.count}

    def create_item(self, body):
        if self.exists:
            raise CosmosError(409)
        self.exists = True
        self.created = True
        self.count = body["count"]


class CounterStoreTests(unittest.TestCase):
    def test_increments_existing_counter(self):
        container = FakeContainer(exists=True, count=7)
        self.assertEqual(increment_counter(container), 8)
        self.assertEqual(container.count, 8)

    def test_creates_and_increments_first_counter(self):
        container = FakeContainer()
        self.assertEqual(increment_counter(container), 1)
        self.assertTrue(container.created)
        self.assertEqual(container.count, 1)

    def test_retries_after_concurrent_first_create(self):
        class ConcurrentContainer(FakeContainer):
            def create_item(self, body):
                self.exists = True
                self.count = body["count"]
                raise CosmosError(409)

        container = ConcurrentContainer()
        self.assertEqual(increment_counter(container), 1)

    def test_propagates_unexpected_storage_errors(self):
        class BrokenContainer(FakeContainer):
            def patch_item(self, *args, **kwargs):
                raise CosmosError(500)

        with self.assertRaises(CosmosError):
            increment_counter(BrokenContainer())


if __name__ == "__main__":
    unittest.main()
