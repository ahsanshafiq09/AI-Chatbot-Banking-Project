# FinAssist — Professional Banking & Management Analytics

A local Python/Streamlit banking simulator for learning and portfolio projects.
The **executive overview appears first after sign-in**. Use the sidebar to switch between the overview, banking and transactions, and the AI assistant.
No real banking services, payment networks or money are connected.

## Professional dashboard

- Executive navy/teal colour scheme, responsive metric cards, account-balance header and polished Plotly chart styling.
- Sidebar navigation to Overview, Banking & transactions and AI assistant.
- A standalone read-only browser preview, `preview.html`, uses fictional sample data. Double-click it to try the dashboard, month filter, transaction search, CSV report and offline chatbot without installing Python. It does not access the Python database.
- Run the Streamlit application for simulated banking operations, sign-in, registration, persistence and optional OpenAI answers.

## Management dashboard features

- A reporting-month filter with an explicit month-to-date label for the current month.
- Live account balance and period inflows, outflows, net cash flow and closing balance.
- Balance waterfall with opening balance, incoming cash, outgoing cash and closing balance.
- Expense pie chart with percentages, six-month grouped cash-flow bar and line chart, and closing-balance trend.
- Management KPIs: transaction volume, outgoing payment count, outflow-to-inflow ratio, and average outgoing payment.
- Category variance table and bar chart versus the prior month; management findings and ledger reconciliation.
- Downloadable management analysis CSV, with month summary and category comparison.
- All calculations derive from the simulated account's transactions in integer pence.

Cash inflows and outflows include transfers and deposits/withdrawals and are not accounting profit or revenue. Prior-month comparisons use a full prior month, even when the current month is incomplete.

## Chatbot features

- Guest chat for general banking questions, even before signing in.
- Signed-in chatbot answers from the current simulated account only.
- Recent transactions, category-level spending and percentage breakdowns.
- Six quick-question buttons and clearable session chat history.
- Educational explanations of loans, cards, deposits and transfers.
- No API key required. Chat is read-only; transactions still require the banking forms.
- The original filename `appBankingAI.py` is supported as an alternative launch command: `python -m streamlit run appBankingAI.py`.

This local assistant uses deterministic intent routing, not a generative model unless optional OpenAI answers are enabled.

## Quick start (Windows)

1. Extract the ZIP and open the extracted `FinAssist_Professional` folder in VS Code.
2. Open Terminal → New Terminal.
3. Run these commands (Python 3.11+ recommended):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501 if the browser does not open automatically.
Click **Launch demo account** to explore the chatbot and dashboard immediately.

## macOS / Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

## Features

- Private, separately seeded demo accounts or persistent fictional customer registration/sign-in.
- Executive dashboard as default view, with dedicated banking and AI assistant navigation.
- SQLite database; password hashing (PBKDF2-HMAC-SHA256 with unique salts).
- Simulated deposits, withdrawals and transfers, with validation and insufficient-funds checks.
- Atomic internal transfers between eligible simulated accounts; demo-only sample payees.
- Available balance, monthly inflows/outflows, and net cash flow.
- Plotly cash-flow bars, expense pie chart with percentages, and balance history line chart.
- Searchable/filterable transaction history and CSV export.
- Optional general-question OpenAI integration; no API key required for the offline assistant.

## Try these chatbot questions

- Check balance
- How much money came in this month?
- Show monthly expenses
- What is my net cash flow?
- Show recent transactions
- How much did I spend on groceries?
- What is a debit card?
- How do I transfer money?
- How do I view transaction history?

To move money, select Banking & transactions in the sidebar. The chatbot cannot execute transactions.
To test an internal transfer, register two fictional customers, note the recipient's account number,
deposit into the sender's account, then transfer to the recipient. Sample payee transfers debit a
demo account without a real recipient. Registered accounts start at zero; demos include sample data.

## Optional OpenAI integration

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, and set your own
`OPENAI_API_KEY` and optionally `OPENAI_MODEL`. Alternatively set the same environment variables.
Restart Streamlit, then enable optional OpenAI answers in the sidebar.
The offline assistant handles core banking questions. If enabled, general questions may be
sent to OpenAI; do not enter personal or confidential information. The integration does not
automatically send database records, account details, balances, or chat history. API charges
and model availability depend on your OpenAI account.

## Project structure

```text
FinAssist_Professional/
├── app.py                    # Streamlit UI, chatbot, charts
├── banking.py                # Database and account logic
├── chatbot.py                # Offline chatbot and intent routing
├── analytics.py              # Pure reporting calculations
├── dashboard.py              # Interactive dashboard and management reporting
├── styles.py                 # Professional visual theme
├── preview.html              # Standalone read-only browser demo
├── appBankingAI.py           # Alternate entry point
├── requirements.txt          # Python packages
├── README.md                 # Instructions
├── .streamlit/
│   ├── config.toml           # Theme and local binding
│   └── secrets.toml.example  # Optional API settings template
├── .gitignore                # Excludes secrets, local database and caches
└── tests/
    ├── test_banking.py       # Standard-library unit tests
    ├── test_chatbot.py       # Chat responses and guest privacy tests
    └── test_analytics.py     # Management reporting and reconciliation
```

The database is created automatically under `data/finassist.db`. Stop the app and delete
that file only if you want to permanently reset the simulator. Alternatively set
`FINASSIST_DB` to a separate local database file.

## Automated tests

From the project folder:

```bash
python -m unittest discover -s tests -v
```

These 23 tests cover banking operations, the offline assistant, cash-flow calculations, month selection, pie percentages, waterfall reconciliation, category variance and CSV export. They do not require Streamlit or a live API.

## GitHub portfolio

Upload the full project folder (including the hidden configuration directory and `.gitignore`)
to your repository. Never commit API keys, actual personal information or local databases.

## Limitations

This educational app uses fictional accounts and data, not real bank integrations.
It is intended for local use; it is not production-ready and has no MFA, production session
management, rate limiting, identity verification, compliance audits, encryption at rest,
or live payment rails. The OpenAI option requires an API key and access to its chosen model.
