import unittest
from datetime import date
from chatbot import ask, classify

class ChatbotTests(unittest.TestCase):
    def setUp(self):
        self.account = {"balance": 123456}
        stamp = date.today().isoformat()
        self.tx = [
            {"timestamp": stamp, "amount": 10000, "category": "Salary", "description": "Salary"},
            {"timestamp": stamp, "amount": -2500, "category": "Shopping", "description": "Shops"},
            {"timestamp": stamp, "amount": -1250, "category": "Groceries", "description": "Food"},
        ]
    def test_guest_privacy(self):
        for q in ("balance", "monthly income", "spending breakdown", "recent transactions", "account details", "cash flow"):
            self.assertIn("Sign in", ask(q, None, self.tx))
    def test_balance(self):
        self.assertIn("£1,234.56", ask("Check balance", self.account, self.tx))
    def test_expenses(self):
        answer = ask("Spending breakdown", self.account, self.tx)
        self.assertIn("£37.50", answer)
        self.assertIn("Shopping: £25.00", answer)
        self.assertIn("66.7%", answer)
    def test_cash_flow_and_income(self):
        self.assertIn("£62.50", ask("Net cash flow", self.account, self.tx))
        self.assertIn("£100.00", ask("Monthly income", self.account, self.tx))
    def test_category(self):
        self.assertIn("Groceries: £12.50", ask("How much did I spend on groceries?", self.account, self.tx))
        self.assertEqual(classify("Shopping expenses"), "expenses")
    def test_history(self):
        self.assertIn("Food", ask("Recent transactions", self.account, self.tx))
    def test_read_only(self):
        self.assertIn("cannot transfer", ask("Transfer £20", self.account, self.tx))
        self.assertEqual(self.account["balance"], 123456)
    def test_security(self):
        self.assertIn("Never share", ask("I forgot my PIN"))
    def test_faq(self):
        self.assertIn("does not issue loans", ask("What is a loan?"))
        self.assertIn("debit card", ask("What is a debit card?"))

if __name__ == "__main__":
    unittest.main()
