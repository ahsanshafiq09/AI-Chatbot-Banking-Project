"""Read-only FinAssist chatbot. No API key or external service is required."""
import re
from collections import defaultdict
from datetime import date
from banking import CATEGORIES, pounds

HELP = ("I can explain banking services, check your simulated balance, monthly income, "
        "spending, cash flow and recent transactions. I can explain money movement, "
        "but cannot perform a payment. Try 'Show recent transactions' or 'Spending breakdown'.")
PRIVATE = {"balance", "income", "expenses", "cashflow", "history", "details", "category"}

def classify(message):
    q = message.casefold().strip()
    if re.search(r"\b(passwords?|pins?|otp|one.time codes?|fraud|scam|security|stolen|lost card)\b", q):
        return "security"
    if re.search(r"\b(loans?|mortgage|borrowing|borrow|overdraft)\b", q):
        return "loans"
    if re.search(r"\b(cards?|credit card|debit card)\b", q):
        return "cards"
    if re.search(r"\b(transfers?|send money|pay someone|payments?)\b", q) and not re.search(r"\b(recent|last|history|statement)\b", q):
        return "transfer"
    if re.search(r"\b(deposit|deposits|withdraw|withdrawal|withdrawals|top up|add money)\b", q) and not re.search(r"\b(total|how much|history|recent|last)\b", q):
        return "movement"
    if re.search(r"\b(cash flow|cashflow|money left|net flow)\b", q):
        return "cashflow"
    if re.search(r"\b(transactions?|history|statement|recent payments?|last payment)\b", q):
        return "history"
    if re.search(r"\b(balance|available funds|how much money do i have|money in my account)\b", q):
        return "balance"
    if re.search(r"\b(income|salary|money in|received|inflow|how much.*deposit)\b", q):
        return "income"
    if re.search(r"\b(account number|sort code|account details)\b", q):
        return "details"
    if re.search(r"\b(expenses?|spending|spend|spent|outgoings?|money out|breakdown|outflow|how much.*withdraw)\b", q):
        return "expenses"
    if any(re.search(r"\b" + re.escape(c.casefold()) + r"\b", q) for c in CATEGORIES):
        return "category"
    if re.fullmatch(r"(hi|hello|hey|good morning|good evening)[! .]*", q):
        return "greeting"
    if re.search(r"\b(help|features|what can you do)\b", q):
        return "help"
    return "general"

def ask(message, account=None, transactions=()):
    """Answer from the signed-in account only; guests never see account data."""
    intent = classify(message)
    if intent in PRIVATE and account is None:
        return "Sign in or launch a private demo account to view your simulated financial information."
    if intent == "security":
        return ("Never share passwords, PINs or one-time codes in chat. For a real lost card or "
                "suspected fraud, contact your bank using its verified contact details. FinAssist is a simulator.")
    if intent == "loans":
        return ("A loan is borrowed money repaid under agreed terms, usually with interest. "
                "FinAssist does not issue loans or make eligibility decisions.")
    if intent == "cards":
        return ("A debit card generally uses available account funds; a credit card uses a credit facility. "
                "FinAssist does not issue or manage real cards.")
    if intent == "transfer":
        return ("Open Money movement → Transfer. Enter an eligible FinAssist account number, amount and reference, "
                "then submit. Demo users can select a fictional sample payee. Chat cannot transfer funds.")
    if intent == "movement":
        return ("Open Money movement → Deposit or Withdrawal. Enter an amount, category and description, "
                "then submit. All funds are simulated; chat cannot move money.")
    if intent == "greeting":
        return "Hello! Welcome to FinAssist. " + HELP
    if intent in ("help", "general"):
        return HELP
    if intent == "balance":
        return f"Your current simulated balance is {pounds(account['balance'])}."
    if intent == "details":
        return "Your fictional account number and sort code are under Account overview. Never share real bank details."
    if intent == "history":
        if not transactions:
            return "There are no simulated transactions yet."
        lines = ["Your five most recent recorded simulated transactions:"]
        for t in list(transactions)[-5:][::-1]:
            lines.append(f"• {t['timestamp'][:10]} · {t['description']} · {pounds(t['amount'])}")
        return "\n\n".join(lines)
    month = date.today().strftime("%Y-%m")
    monthly = [t for t in transactions if t["timestamp"].startswith(month)]
    if intent == "income":
        return f"Money received this month: {pounds(sum(t['amount'] for t in monthly if t['amount'] > 0))}."
    if intent == "cashflow":
        return f"Your net cash flow this month is {pounds(sum(t['amount'] for t in monthly))}."
    buckets = defaultdict(int)
    for t in monthly:
        if t["amount"] < 0:
            buckets[t["category"]] += -t["amount"]
    total = sum(buckets.values())
    matches = [c for c in CATEGORIES if re.search(r"\b" + re.escape(c.casefold()) + r"\b", message.casefold())]
    if matches:
        return "This month's recorded spending:\n\n" + "\n\n".join(f"• {c}: {pounds(buckets[c])}" for c in matches)
    if intent == "category":
        return "Ask about spending by category, for example 'How much did I spend on groceries?'"
    if not total:
        return "You have no recorded outgoing transactions this month."
    lines = [f"Total money out this month: {pounds(total)}."]
    lines += [f"• {c}: {pounds(v)} ({v/total:.1%})" for c, v in sorted(buckets.items(), key=lambda pair: -pair[1])]
    return "\n\n".join(lines)
