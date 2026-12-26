"""SQLite-backed simulated banking, using integer pence for every operation."""
import sqlite3, hashlib, secrets, re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from datetime import datetime, timezone

DB = Path(__file__).parent / "data" / "finassist.db"

def connect(path=DB):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db

def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 310000).hex()
    return f"{salt}:{digest}"

def check_password(password, saved):
    return secrets.compare_digest(password_hash(password, saved.split(":")[0]), saved)

def init_db(path=DB):
    with connect(path) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
          id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
          password TEXT NOT NULL, account TEXT UNIQUE NOT NULL, balance INTEGER NOT NULL CHECK(balance>=0)
        );
        CREATE TABLE IF NOT EXISTS transactions (
          id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
          date TEXT NOT NULL, kind TEXT NOT NULL, description TEXT NOT NULL,
          category TEXT NOT NULL, amount INTEGER NOT NULL, balance_after INTEGER NOT NULL
        );
        """)
        if not db.execute("SELECT 1 FROM users WHERE email=?", ("demo@finassist.local",)).fetchone():
            cursor = db.execute("INSERT INTO users(name,email,password,account,balance) VALUES(?,?,?,?,?)",
                ("Alex Morgan","demo@finassist.local",password_hash("DemoBank123!"),"10000001",245080))
            uid = cursor.lastrowid
            seed = [
                ("2026-12-01","Deposit","Salary","Income",320000),
                ("2026-12-02","Withdrawal","Rent","Housing",-85000),
                ("2026-12-04","Withdrawal","Supermarket","Groceries",-8650),
                ("2026-12-07","Withdrawal","Transport card","Transport",-4200),
                ("2026-12-11","Withdrawal","Internet & phone","Bills",-6390),
                ("2026-12-15","Deposit","Refund","Other income",12500),
                ("2026-12-18","Withdrawal","Dining","Lifestyle",-5180),
                ("2026-12-23","Withdrawal","Groceries","Groceries",-3000),
            ]
            balance = 0
            for date, kind, desc, cat, amt in seed:
                balance += amt
                db.execute("INSERT INTO transactions(user_id,date,kind,description,category,amount,balance_after) VALUES(?,?,?,?,?,?,?)",
                    (uid,date,kind,desc,cat,amt,balance))
            db.execute("UPDATE users SET balance=? WHERE id=?", (balance,uid))
        if not db.execute("SELECT 1 FROM users WHERE account='10000002'").fetchone():
            db.execute("INSERT INTO users(name,email,password,account,balance) VALUES(?,?,?,?,0)",
                ("Jamie Taylor","recipient@finassist.local",password_hash(secrets.token_urlsafe(24)),"10000002"))

def register(name,email,password,path=DB):
    name,email = name.strip(),email.strip().lower()
    if not 2 <= len(name) <= 80 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email) or len(email)>254 or not 10<=len(password)<=128:
        raise ValueError("Use a valid name, email and password of 10–128 characters.")
    try:
        with connect(path) as db:
            account = str(20000000+secrets.randbelow(80000000))
            while db.execute("SELECT 1 FROM users WHERE account=?",(account,)).fetchone():
                account = str(20000000+secrets.randbelow(80000000))
            cur = db.execute("INSERT INTO users(name,email,password,account,balance) VALUES(?,?,?,?,0)",
                (name,email,password_hash(password),account))
            return cur.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError("An account with this email already exists.") from None

def login(email,password,path=DB):
    with connect(path) as db:
        user = db.execute("SELECT * FROM users WHERE email=?",(email.strip().lower(),)).fetchone()
        return user["id"] if user and check_password(password,user["password"]) else None

def account(user_id,path=DB):
    with connect(path) as db:
        row = db.execute("SELECT id,name,email,account,balance FROM users WHERE id=?",(user_id,)).fetchone()
        if row is None: raise ValueError("Account not found.")
        return dict(row)

def history(user_id,path=DB):
    with connect(path) as db:
        return [dict(r) for r in db.execute("SELECT date,kind,description,category,amount,balance_after FROM transactions WHERE user_id=? ORDER BY id",(user_id,))]

def pennies(amount):
    try:
        value=Decimal(str(amount))
        if not value.is_finite() or value<=0 or value>Decimal("1000000") or value!=value.quantize(Decimal(".01")):
            raise ValueError
        return int(value*100)
    except (InvalidOperation,ValueError):
        raise ValueError("Enter an amount from £0.01 to £1,000,000, with at most two decimal places.") from None

def money(pence):
    return f"£{pence/100:,.2f}"

def transact(user_id, kind, amount, description="", category="Other", destination=None, path=DB):
    if kind not in ("Deposit","Withdrawal","Transfer"): raise ValueError("Unsupported operation.")
    if kind == "Withdrawal" and category not in ("Groceries","Housing","Transport","Bills","Lifestyle","Other"):
        raise ValueError("Invalid expense category.")
    amt=pennies(amount)
    date=datetime.now(timezone.utc).date().isoformat()
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        user=db.execute("SELECT * FROM users WHERE id=?",(user_id,)).fetchone()
        if not user: raise ValueError("Account not found.")
        delta=amt if kind=="Deposit" else -amt
        new=user["balance"]+delta
        if new<0: raise ValueError("Insufficient funds.")
        recipient=None
        if kind=="Transfer":
            recipient=db.execute("SELECT * FROM users WHERE account=?",(str(destination).strip(),)).fetchone()
            if not recipient or recipient["id"]==user_id: raise ValueError("Choose a valid different FinAssist account.")
            category="Transfers"
            description=f"To {recipient['name']} · {recipient['account']}"
        elif kind=="Deposit": category="Income"
        desc=(description.strip() or kind)[:120]
        db.execute("UPDATE users SET balance=? WHERE id=?",(new,user_id))
        db.execute("INSERT INTO transactions(user_id,date,kind,description,category,amount,balance_after) VALUES(?,?,?,?,?,?,?)",
                   (user_id,date,kind,desc,category,delta,new))
        if recipient:
            received=recipient["balance"]+amt
            db.execute("UPDATE users SET balance=? WHERE id=?",(received,recipient["id"]))
            db.execute("INSERT INTO transactions(user_id,date,kind,description,category,amount,balance_after) VALUES(?,?,?,?,?,?,?)",
                       (recipient["id"],date,"Transfer received",f"From {user['name']}","Transfers received",amt,received))
        return new
