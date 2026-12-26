# FinAssist AI Banking Chatbot

A Python + Streamlit learning project with a chatbot-first dashboard, offline machine-learning intent recognition, and persistent simulated banking data.

## Run on Windows

1. Install Python 3.10 or later.
2. Extract the ZIP and open PowerShell in the project folder.
3. Run:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux, replace `.venv\Scripts\python.exe` with `.venv/bin/python`.

Open the local URL shown by Streamlit (normally http://localhost:8501).

## Demo login

- Email: demo@finassist.local
- Password: DemoBank123!
- Test transfer recipient: 10000002

The app automatically creates a local SQLite database on first run. You can also register a new simulated account. All figures are fictional, GBP-denominated, and educational.

## Features
- Sign-in and registration with salted PBKDF2 password hashing.
- AI chatbot using an offline, small multinomial naive Bayes intent classifier (no API key).
- Balance, spending, income, and recent transaction questions.
- Deposit, withdrawal, and internal transfers with explicit confirmation.
- Transaction search, filtering and CSV export (CSV currency values are integer pence).
- Plotly cash-flow, expense and balance charts.
- SQLite persistence and atomic transfers.

## Architecture
- `app.py`: Streamlit interface and dashboard
- `assistant.py`: local intent classifier and account-aware responses
- `banking.py`: data access, authentication and transactional banking logic
- `test_banking.py`: automated backend tests

Run tests with `python -m unittest -v`.

## Important limitations
This is a local educational prototype, not a production banking system. It is not connected to real bank accounts or payment networks. The classifier recognises a limited set of intents; it is not a generative LLM and does not perform transactions via chat. Do not enter real banking details. Production use would require security review, rate limiting, stronger session infrastructure, monitoring, audit controls, regulatory compliance and secrets management.
