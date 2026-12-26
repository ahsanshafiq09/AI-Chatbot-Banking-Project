import tempfile
import unittest
from pathlib import Path
from banking import Bank, chatbot_reply, pence

class BankingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "test.db"
        self.bank = Bank(self.db)
        self.first = self.bank.register("Alice", "alice@example.invalid", "test-password-1")
        self.second = self.bank.register("Bob", "bob@example.invalid", "test-password-2")

    def test_auth_and_duplicate(self):
        self.assertEqual(self.bank.authenticate("ALICE@example.invalid", "test-password-1"), self.first)
        self.assertIsNone(self.bank.authenticate("alice@example.invalid", "wrong"))
        with self.assertRaises(ValueError):
            self.bank.register("Alice", "alice@example.invalid", "test-password-1")

    def test_deposit_withdraw_and_persistence(self):
        self.bank.deposit(self.first, "100.10")
        self.bank.withdraw(self.first, "25.05", "Shopping")
        self.assertEqual(Bank(self.db).account(self.first)["balance"], 7505)
        self.assertEqual(len(self.bank.transactions(self.first)), 2)
        self.assertEqual(self.bank.transactions(self.second), [])

    def test_transfer_is_atomic(self):
        self.bank.deposit(self.first, "100.00")
        self.bank.transfer(self.first, "40", self.bank.account(self.second)["account_no"])
        self.assertEqual(self.bank.account(self.first)["balance"], 6000)
        self.assertEqual(self.bank.account(self.second)["balance"], 4000)
        before = self.bank.transactions(self.first)
        with self.assertRaises(ValueError):
            self.bank.transfer(self.first, "100", self.bank.account(self.second)["account_no"])
        self.assertEqual(self.bank.transactions(self.first), before)
        self.assertEqual(self.bank.account(self.second)["balance"], 4000)

    def test_invalid_amounts(self):
        for amount in ["0", "-1", "0.001", "NaN", "Infinity", "abc", "1000000.01"]:
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                pence(amount)
        with self.assertRaises(ValueError):
            self.bank.withdraw(self.first, "1")

    def test_invalid_recipient_and_external(self):
        self.bank.deposit(self.first, "100")
        with self.assertRaises(ValueError):
            self.bank.transfer(self.first, "10", self.bank.account(self.first)["account_no"])
        with self.assertRaises(ValueError):
            self.bank.transfer(self.first, "10", "nonsense")
        with self.assertRaises(ValueError):
            self.bank.transfer(self.first, "10", None)
        self.assertEqual(self.bank.account(self.first)["balance"], 10000)

    def test_demo_and_chat(self):
        demo = self.bank.demo()
        balance = self.bank.account(demo)["balance"]
        self.assertGreater(balance, 0)
        self.bank.transfer(demo, "1.23")
        self.assertEqual(self.bank.account(demo)["balance"], balance-123)
        self.assertIn("balance", chatbot_reply("Check balance", self.bank.account(demo), self.bank.transactions(demo)))
        self.assertEqual(self.bank.account(self.first)["balance"], 0)

if __name__ == "__main__":
    unittest.main()
