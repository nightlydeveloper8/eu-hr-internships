import unittest

from collector.adapters import Client
from collector.runtime import BudgetClient, CollectionBudgetExceeded


class ClientCheckTests(unittest.TestCase):
    def test_unbudgeted_client_check_is_a_noop(self):
        client = Client()
        self.assertIsNone(client.check())
        # Bounded-client detection must keep rejecting the plain client.
        self.assertFalse(all(hasattr(client, k) for k in ('remaining', 'requests', 'deadline')))

    def test_budget_client_still_enforces_limits(self):
        client = BudgetClient(seconds=60, max_requests=0)
        with self.assertRaises(CollectionBudgetExceeded):
            client.check()


if __name__ == '__main__':
    unittest.main()
