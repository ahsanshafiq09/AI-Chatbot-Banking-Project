"""Offline AI chatbot: a small multinomial naive Bayes intent classifier."""
import math, re
from collections import Counter
from banking import money

TRAINING = {
 "balance":["what is my balance","how much money do I have","available funds","check account balance","how much in my account","current balance"],
 "spending":["how much did I spend","show my expenses","spending breakdown","largest expense category","where did my money go","total outgoings"],
 "income":["what is my income","how much deposited","money coming in","total credits","total income","cash inflow"],
 "history":["show my transaction history","recent transactions","last payment","account statement","list account activity","last transactions"],
 "deposit":["how do I deposit money","add funds","deposit cash","top up my account","credit my account"],
 "withdrawal":["how do I withdraw","take money out","withdraw cash","cash withdrawal","make a withdrawal"],
 "transfer":["how do I transfer money","send money to another account","make a transfer","pay another account","send payment"],
 "greeting":["hello","hi","hey","good morning","good evening"],
 "help":["what can you do","help me","how does this work","features","what can I ask"],
}
def tokens(text): return re.findall(r"[a-z]+",text.lower())
COUNTS={intent:Counter(w for phrase in phrases for w in tokens(phrase)) for intent,phrases in TRAINING.items()}
VOCAB=set().union(*(c.keys() for c in COUNTS.values()))

def predict(question):
    words=[w for w in tokens(question) if w in VOCAB]
    if not words: return "unknown"
    scores={}
    for intent,counts in COUNTS.items():
        denom=sum(counts.values())+len(VOCAB)
        scores[intent]=sum(math.log((counts[w]+1)/denom) for w in words)
    ranked=sorted(scores,key=scores.get,reverse=True)
    if scores[ranked[0]]-scores[ranked[1]]<0.30: return "unknown"
    return ranked[0]

def answer(question, user, transactions):
    intent=predict(question)
    if intent=="balance": return f"Your available balance is **{money(user['balance'])}**."
    if intent=="spending":
        expenses=Counter()
        for t in transactions:
            if t["amount"]<0: expenses[t["category"]]+=-t["amount"]
        if not expenses: return "There are no outgoing transactions yet."
        cat,amt=expenses.most_common(1)[0]
        return f"You have spent **{money(sum(expenses.values()))}** across all recorded transactions. Your largest outgoing category is **{cat}** ({money(amt)})."
    if intent=="income":
        return f"Your recorded incoming transactions total **{money(sum(t['amount'] for t in transactions if t['amount']>0))}**."
    if intent=="history":
        if not transactions: return "You haven't made any transactions yet."
        return "Your five most recent transactions:\n\n"+"\n".join(f"- {t['date']} · {t['description']} · {'+' if t['amount']>0 else '−'}{money(abs(t['amount']))}" for t in reversed(transactions[-5:]))
    if intent=="deposit": return "Open **Banking operations → Deposit**, enter an amount and confirm your simulated deposit."
    if intent=="withdrawal": return "Open **Banking operations → Withdrawal**, enter the amount and category, then confirm. You cannot withdraw more than your balance."
    if intent=="transfer": return "Open **Banking operations → Transfer**, enter the recipient's FinAssist account number and amount, and confirm. The demo recipient is **10000002**."
    if intent=="greeting": return f"Hello, {user['name'].split()[0]}! How can I help with your demo banking account today?"
    return "I can check your balance, summarise income or spending, show recent transactions, and explain deposits, withdrawals and transfers. Try asking: **What is my balance?** I cannot execute transactions through chat."
