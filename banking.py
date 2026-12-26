"""SQLite-backed banking simulator. All currency is stored as integer pence."""
from contextlib import contextmanager
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import hmac
import os
from pathlib import Path
import re
import secrets
import sqlite3
import uuid

CATEGORIES = ("Salary", "Housing", "Groceries", "Shopping", "Transport", "Bills", "Entertainment", "Transfer", "Deposit", "Withdrawal", "Other")
MAX_PENCE = 100_000_000
DEFAULT_DB = Path(os.environ.get("FINASSIST_DB", Path(__file__).parent / "data" / "finassist.db"))

def pounds(value):
    return f"{'−' if value < 0 else ''}£{abs(value) / 100:,.2f}"

def pence(value):
    try:
        number = Decimal(str(value))
        if not number.is_finite() or number <= 0 or number > Decimal(MAX_PENCE) / 100 or number != number.quantize(Decimal("0.01")):
            raise ValueError
        return int(number * 100)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Enter a positive amount of up to £1,000,000, with at most two decimal places.") from None

def _password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)

class Bank:
    def __init__(self, db=DEFAULT_DB):
        self.path = Path(db)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as con:
            con.executescript("""
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY,
                    email TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    account_no TEXT UNIQUE NOT NULL,
                    salt BLOB NOT NULL,
                    password_hash BLOB NOT NULL,
                    balance INTEGER NOT NULL DEFAULT 0 CHECK(balance >= 0),
                    demo INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY,
                    account_id INTEGER NOT NULL REFERENCES accounts(id),
                    timestamp TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount INTEGER NOT NULL CHECK(amount <> 0),
                    balance_after INTEGER NOT NULL CHECK(balance_after >= 0),
                    reference TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS tx_account ON transactions(account_id, id);
            """)

    @contextmanager
    def connect(self):
        con = sqlite3.connect(self.path, timeout=15)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        try:
            yield con
            con.commit()
        except BaseException:
            con.rollback()
            raise
        finally:
            con.close()

    def register(self, name, email, password, demo=False):
        name, email = name.strip(), email.strip().lower()
        if not 1 <= len(name) <= 80:
            raise ValueError("Enter a name between 1 and 80 characters.")
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or len(email) > 254:
            raise ValueError("Enter a valid email address.")
        if not 10 <= len(password) <= 128:
            raise ValueError("Use a password between 10 and 128 characters.")
        salt = secrets.token_bytes(16)
        digest = _password(password, salt)
        try:
            with self.connect() as con:
                con.execute("BEGIN IMMEDIATE")
                while True:
                    account_no = str(secrets.randbelow(90_000_000) + 10_000_000)
                    if not con.execute("SELECT 1 FROM accounts WHERE account_no=?", (account_no,)).fetchone():
                        break
                cursor = con.execute("INSERT INTO accounts(email,name,account_no,salt,password_hash,demo) VALUES(?,?,?,?,?,?)", (email,name,account_no,salt,digest,int(demo)))
                account_id = cursor.lastrowid
                if demo:
                    self._seed(con, account_id)
                return account_id
        except sqlite3.IntegrityError:
            raise ValueError("An account with those details already exists.") from None

    def demo(self):
        return self.register("Demo Customer", f"{uuid.uuid4().hex}@demo.invalid", secrets.token_urlsafe(24), demo=True)

    def authenticate(self, email, password):
        if len(password) > 128:
            return None
        with self.connect() as con:
            row = con.execute("SELECT id,salt,password_hash,demo FROM accounts WHERE email=?", (email.strip().lower(),)).fetchone()
        salt = row["salt"] if row else bytes(16)
        actual = _password(password, salt)
        expected = row["password_hash"] if row else bytes(32)
        if hmac.compare_digest(actual, expected) and row and not row["demo"]:
            return row["id"]
        return None

    def account(self, account_id):
        with self.connect() as con:
            row = con.execute("SELECT id,name,account_no,balance,demo FROM accounts WHERE id=?", (account_id,)).fetchone()
        if not row:
            raise ValueError("Account not found.")
        return dict(row)

    def transactions(self, account_id):
        with self.connect() as con:
            return [dict(r) for r in con.execute("SELECT timestamp,description,category,amount,balance_after,reference FROM transactions WHERE account_id=? ORDER BY id", (account_id,))]

    @staticmethod
    def _post(con, account_id, amount, description, category, reference, timestamp=None):
        if category not in CATEGORIES or not 1 <= len(description.strip()) <= 120:
            raise ValueError("Select a category and enter a description (1–120 characters).")
        row = con.execute("SELECT balance FROM accounts WHERE id=?", (account_id,)).fetchone()
        if not row:
            raise ValueError("Account not found.")
        balance = row["balance"] + amount
        if balance < 0:
            raise ValueError("Insufficient funds.")
        con.execute("UPDATE accounts SET balance=? WHERE id=?", (balance, account_id))
        con.execute("INSERT INTO transactions(account_id,timestamp,description,category,amount,balance_after,reference) VALUES(?,?,?,?,?,?,?)",
                    (account_id, timestamp or datetime.now(timezone.utc).isoformat(), description.strip(), category, amount, balance, reference))
        return balance

    def deposit(self, account_id, amount, category="Deposit", description="Deposit"):
        if category not in ("Salary", "Deposit", "Other"):
            raise ValueError("Invalid deposit category.")
        with self.connect() as con:
            con.execute("BEGIN IMMEDIATE")
            return self._post(con, account_id, pence(amount), description, category, uuid.uuid4().hex[:12])

    def withdraw(self, account_id, amount, category="Withdrawal", description="Withdrawal"):
        if category in ("Salary", "Deposit", "Transfer") or category not in CATEGORIES:
            raise ValueError("Invalid withdrawal category.")
        with self.connect() as con:
            con.execute("BEGIN IMMEDIATE")
            return self._post(con, account_id, -pence(amount), description, category, uuid.uuid4().hex[:12])

    def transfer(self, account_id, amount, recipient_no=None, reference="Payment"):
        value = pence(amount)
        if not 1 <= len(reference.strip()) <= 80:
            raise ValueError("Enter a payment reference (1–80 characters).")
        with self.connect() as con:
            con.execute("BEGIN IMMEDIATE")
            source = con.execute("SELECT id,account_no,demo FROM accounts WHERE id=?", (account_id,)).fetchone()
            if not source:
                raise ValueError("Account not found.")
            ref = uuid.uuid4().hex[:12]
            if recipient_no is None:
                if not source["demo"]:
                    raise ValueError("External sample transfers are only available in demo mode.")
                return self._post(con, account_id, -value, f"Sample payee: {reference}", "Transfer", ref)
            recipient = con.execute("SELECT id,demo,account_no FROM accounts WHERE account_no=?", (recipient_no.strip(),)).fetchone()
            if not recipient or recipient["demo"] != source["demo"]:
                raise ValueError("Recipient is not an eligible FinAssist account.")
            if recipient["id"] == source["id"]:
                raise ValueError("Choose an account other than your own.")
            balance = self._post(con, account_id, -value, f"To ••{recipient['account_no'][-4:]}: {reference}", "Transfer", ref)
            self._post(con, recipient["id"], value, f"From ••{source['account_no'][-4:]}: {reference}", "Transfer", ref)
            return balance

    def _seed(self, con, account_id):
        today = date.today()
        current = today.year * 12 + today.month - 1
        for i in range(6):
            year, month0 = divmod(current - 5 + i, 12)
            month = month0 + 1
            items = [
                ("Monthly salary", "Salary", 350000, 1),
                ("Rent", "Housing", -103500, 2),
                ("Groceries", "Groceries", -34500 - i * 500, 4),
                ("Shopping", "Shopping", -46000 + i * 300, 8),
                ("Transport", "Transport", -23000, 12),
                ("Utilities", "Bills", -23000, 18),
            ]
            for name, category, value, day in items:
                if i == 5 and day > today.day:
                    continue
                stamp = datetime(year, month, day, 10, tzinfo=timezone.utc).isoformat()
                self._post(con, account_id, value, name, category, uuid.uuid4().hex[:12], stamp)

def chatbot_reply(question, account, transactions):
    """Deterministic, offline assistant; never performs banking actions."""
    q = question.lower()
    month = date.today().strftime("%Y-%m")
    this_month = [t for t in transactions if t["timestamp"].startswith(month)]
    if any(w in q for w in ("password", "pin", "security", "fraud", "scam")):
        return "Never share passwords, PINs or one-time codes in chat. FinAssist uses simulated accounts. For a real security incident, contact your bank using its verified contact details."
    if any(w in q for w in ("transfer", "send money", "pay someone")):
        return "Open Money movement → Transfer. Enter an eligible FinAssist account number and an amount, then submit. Demo users can also select a fictional sample payee. Chat cannot move money."
    if any(w in q for w in ("deposit", "withdraw", "add money")):
        return "Open Money movement and choose Deposit or Withdrawal. Enter an amount and category before submitting. All funds are simulated; chat cannot execute transactions."
    if "balance" in q:
        return f"Your current simulated balance is {pounds(account['balance'])}."
    if "income" in q or "salary" in q:
        return f"Money received this month: {pounds(sum(t['amount'] for t in this_month if t['amount'] > 0))}."
    if any(w in q for w in ("expense", "spend", "spent", "outgoing")):
        return f"Total money out this month: {pounds(-sum(t['amount'] for t in this_month if t['amount'] < 0))}. See Expense breakdown for categories."
    if "saving" in q or "cash flow" in q:
        return f"Your net cash flow this month is {pounds(sum(t['amount'] for t in this_month))}."
    if "transaction" in q or "history" in q:
        return "Use Transaction history to view, filter and export your simulated payments as a CSV file."
    if "account" in q or "sort code" in q:
        return "Your fictional account details are under Account overview. Never enter real bank details into this demonstration."
    return "I can check balance, income, expenses and net cash flow or explain deposits, withdrawals, transfers and transaction history. What would you like to know?"
