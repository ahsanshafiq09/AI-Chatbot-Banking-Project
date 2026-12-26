"""FinAssist: dashboard-first Streamlit banking demonstration."""
import os
import pandas as pd
import streamlit as st
from banking import Bank, CATEGORIES, pounds
from chatbot import ask, classify
from dashboard import render_dashboard
from styles import apply_styles

st.set_page_config(page_title="FinAssist | Digital banking", page_icon="🏦", layout="wide")
apply_styles()

@st.cache_resource
def get_bank():
    return Bank()

bank = get_bank()
if "uid" not in st.session_state:
    st.session_state.uid = None
if "messages" not in st.session_state:
    st.session_state.messages = []

def login(account_id):
    st.session_state.uid = account_id
    st.session_state.messages = [{"role": "assistant", "content": "Welcome to FinAssist! Ask me about your balance, monthly spending, cash flow or banking transactions."}]
    st.session_state.pop("prompt", None)
    st.session_state.pop("guest_messages", None)
    st.session_state.pop("report_month", None)
    st.session_state.pop("workspace_view", None)
    st.session_state.pop("flash", None)
    st.rerun()

def get_secret(name, default=""):
    try:
        return os.getenv(name) or st.secrets.get(name, default)
    except (FileNotFoundError, KeyError, AttributeError):
        return os.getenv(name, default)

def answer(question, account, transactions, use_ai):
    offline = ask(question, account, transactions)
    if not use_ai or classify(question) != "general":
        return offline
    # Do not send account information, balances, chat history or transactions
    # to an external model. Only the current, user-approved general question.
    sensitive = ("balance", "income", "expense", "spend", "spent", "salary", "transaction", "account", "saving", "cash flow", "password", "pin", "fraud", "scam", "transfer", "withdraw", "deposit")
    if any(term in question.lower() for term in sensitive):
        return offline
    try:
        from openai import OpenAI
        client = OpenAI(api_key=get_secret("OPENAI_API_KEY"), timeout=20, max_retries=0)
        result = client.chat.completions.create(
            model=get_secret("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role":"system","content":"You are FinAssist, a simulator's general banking education assistant. You cannot access accounts, balances, transactions or perform banking actions. Give concise general educational answers only. Never request credentials or personal information. Do not give personalized financial or investment recommendations. For real account issues direct users to their bank."},
                {"role":"user","content":question[:1000]}
            ],
            max_tokens=350
        )
        return result.choices[0].message.content or offline
    except Exception:
        return offline + "\n\n(OpenAI unavailable; offline assistant is active.)"

header, badge = st.columns([4, 1])
with header:
    st.markdown('<div class="brand"><div class="brand-symbol">F</div><div>Fin<span>Assist</span></div></div><div class="muted">Financial analytics &amp; banking</div>', unsafe_allow_html=True)
with badge:
    st.markdown('<span class="demo">Simulated banking</span>', unsafe_allow_html=True)

if st.session_state.uid is None:
    st.title("Your finances, all in one place.")
    st.write("Explore a simulated banking workspace. No real funds or bank connections are involved.")
    left, right = st.columns([1, 1], gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Explore FinAssist")
            st.write("Open a private demo account with sample transactions, a chatbot and interactive financial charts.")
            if st.button("Launch demo account", type="primary", use_container_width=True):
                login(bank.demo())
            st.caption("No sign-up or API key needed.")
    with right:
        with st.container(border=True):
            sign_in, sign_up = st.tabs(["Sign in", "Create account"])
            with sign_in:
                with st.form("login"):
                    email = st.text_input("Email")
                    password = st.text_input("Password", type="password")
                    submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
                if submitted:
                    uid = bank.authenticate(email, password)
                    if uid is None:
                        st.error("Incorrect email or password.")
                    else:
                        login(uid)
            with sign_up:
                with st.form("register"):
                    name = st.text_input("Display name", max_chars=80)
                    email_new = st.text_input("Demo email", max_chars=254, help="Use fictional details for this training project.")
                    password_new = st.text_input("Password (at least 10 characters)", type="password", max_chars=128)
                    confirmation = st.text_input("Confirm password", type="password", max_chars=128)
                    register = st.form_submit_button("Create simulated account", type="primary", use_container_width=True)
                if register:
                    try:
                        if password_new != confirmation:
                            raise ValueError("Passwords do not match.")
                        login(bank.register(name, email_new, password_new))
                    except ValueError as exc:
                        st.error(str(exc))
    with st.container(border=True):
        st.subheader("Ask FinAssist")
        st.caption("Guest chatbot · general banking help only. Sign in to view simulated account information.")
        if "guest_messages" not in st.session_state:
            st.session_state.guest_messages = [{"role":"assistant", "content":"Hello! Ask me about cards, loans, transfers or how FinAssist works."}]
        with st.container(height=220, border=False):
            for message in st.session_state.guest_messages:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
        guest = st.chat_input("Ask a general banking question…", key="guest_chat", max_chars=500)
        if guest and guest.strip():
            st.session_state.guest_messages.extend([{"role":"user","content":guest.strip()}, {"role":"assistant","content":ask(guest.strip())}])
            st.session_state.guest_messages = st.session_state.guest_messages[-30:]
            st.rerun()
    st.stop()

uid = st.session_state.uid
account = bank.account(uid)
transactions = bank.transactions(uid)

with st.sidebar:
    st.header("FinAssist")
    st.write(account["name"])
    st.caption("Demo customer" if account["demo"] else "Simulated current account")
    st.divider()
    view = st.radio("Workspace", ["Overview", "Banking & transactions", "AI assistant"], key="workspace_view")
    st.divider()
    st.markdown("**AI assistant settings**")
    key_available = bool(get_secret("OPENAI_API_KEY"))
    use_ai = st.checkbox("Enable optional OpenAI answers", disabled=not key_available, value=False, help="Only general questions may be sent to the configured API.")
    st.caption("Share only non-sensitive general questions." if key_available else "Offline assistant active. An API key is optional.")
    st.divider()
    if st.button("Sign out", use_container_width=True):
        for key in ("uid", "messages", "prompt", "flash", "guest_messages", "report_month", "workspace_view"):
            st.session_state.pop(key, None)
        st.rerun()
    st.caption("Educational simulator · No real money")

if view == "Overview":
    render_dashboard(account, transactions)
elif view == "Banking & transactions":
    st.title("Banking & transactions")
    st.caption("Manage simulated deposits, withdrawals and internal transfers.")
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))

    def submit_action(action):
        try:
            action()
            st.session_state.flash = "Simulated transaction completed successfully."
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    with st.container(border=True):
        st.subheader("Money movement")
        deposit_tab, withdraw_tab, transfer_tab = st.tabs(["Deposit", "Withdrawal", "Transfer"])
        with deposit_tab:
            with st.form("deposit"):
                a, b, c = st.columns([1, 1, 2])
                amount = a.text_input("Amount (£)", placeholder="100.00")
                category = b.selectbox("Category", ["Deposit", "Salary", "Other"])
                desc = c.text_input("Description", value="Deposit", max_chars=120)
                submitted = st.form_submit_button("Deposit simulated funds", type="primary")
            if submitted:
                submit_action(lambda: bank.deposit(uid, amount, category, desc))
        with withdraw_tab:
            with st.form("withdraw"):
                a,b,c = st.columns([1, 1, 2])
                amount_out = a.text_input("Amount (£)", placeholder="25.00")
                category_out = b.selectbox("Category", ["Withdrawal", "Housing", "Groceries", "Shopping", "Transport", "Bills", "Entertainment", "Other"])
                desc_out = c.text_input("Description", value="Withdrawal", max_chars=120)
                submitted = st.form_submit_button("Withdraw simulated funds", type="primary")
            if submitted:
                submit_action(lambda: bank.withdraw(uid, amount_out, category_out, desc_out))
        with transfer_tab:
            sample = st.checkbox("Use a fictional sample payee", value=True) if account["demo"] else False
            with st.form("transfer"):
                a,b,c = st.columns([1, 1, 2])
                transfer_amount = a.text_input("Amount (£)", placeholder="50.00")
                recipient_no = b.text_input("FinAssist account number", disabled=sample, max_chars=8)
                reference = c.text_input("Payment reference", value="Payment", max_chars=80)
                submitted = st.form_submit_button("Submit simulated transfer", type="primary")
            if submitted:
                submit_action(lambda: bank.transfer(uid, transfer_amount, None if sample else recipient_no, reference))
            st.caption("Transfers work only within this local simulator. No external payment network is connected.")

    # Searchable transaction history
    if transactions:
        df = pd.DataFrame(transactions)
        df["date"] = pd.to_datetime(df["timestamp"], utc=True)
        df["amount_gbp"] = df["amount"] / 100
        df["balance_gbp"] = df["balance_after"] / 100
        with st.container(border=True):
            st.subheader("Transaction history")
            filters = st.columns([2, 1])
            query = filters[0].text_input("Search transactions", placeholder="Description or reference")
            category_filter = filters[1].selectbox("Category filter", ["All"] + sorted(df.category.unique().tolist()))
            shown = df.copy()
            if query:
                shown = shown[shown.description.str.contains(query, case=False, regex=False) | shown.reference.str.contains(query, case=False, regex=False)]
            if category_filter != "All":
                shown = shown[shown.category == category_filter]
            shown = shown.sort_values("date", ascending=False, kind="stable")
            export = pd.DataFrame({
                "Date":shown.date.dt.strftime("%Y-%m-%d %H:%M UTC"), "Description":shown.description,
                "Category":shown.category,"Amount (£)":shown.amount_gbp,"Balance (£)":shown.balance_gbp,"Reference":shown.reference
            })
            st.dataframe(export, hide_index=True, use_container_width=True,
                         column_config={"Amount (£)":st.column_config.NumberColumn(format="£%.2f"), "Balance (£)":st.column_config.NumberColumn(format="£%.2f")})
            # Prevent spreadsheet formulas in exported user-supplied descriptions.
            csv_export = export.copy()
            csv_export["Description"] = csv_export["Description"].map(lambda v: "'" + v if v.lstrip().startswith(("=", "+", "-", "@", "\\t", "\\r")) else v)
            st.download_button("Export filtered transactions (.csv)", csv_export.to_csv(index=False).encode("utf-8"), file_name="finassist_transactions.csv", mime="text/csv")
    else:
        st.info("No transactions yet. Deposit simulated funds to populate your transaction history.")
else:
    st.title("AI banking assistant")
    st.caption("Ask questions about the latest recorded simulated account data.")
    # Chatbot follows the dashboard and transaction management.
    with st.container(border=True):
        head, clear = st.columns([4, 1])
        with head:
            st.subheader("AI Banking Assistant")
            st.caption("Optional OpenAI answers enabled" if use_ai else "Local banking assistant · No API key required")
        with clear:
            if st.button("Clear chat", use_container_width=True):
                st.session_state.messages = [{"role":"assistant","content":"Hello! How can I help you today?"}]
                st.rerun()

        shortcuts = st.columns(3)
        for i, suggested in enumerate(["Check balance", "Monthly income", "Spending breakdown", "Recent transactions", "Net cash flow", "How do I transfer money?"]):
            if shortcuts[i % 3].button(suggested, key=f"quick_{i}", use_container_width=True):
                st.session_state.prompt = suggested
        with st.container(height=340, border=False):
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
        typed = st.chat_input("Ask FinAssist about your finances…", key="account_chat", max_chars=1000)
        suggested_question = st.session_state.pop("prompt", None)
        question = typed or suggested_question
        if question and question.strip():
            with st.spinner("Getting your answer…"):
                reply = answer(question.strip(), account, transactions, use_ai)
            st.session_state.messages.extend([{"role":"user","content":question.strip()}, {"role":"assistant","content":reply}])
            st.session_state.messages = st.session_state.messages[-30:]
            st.rerun()

st.caption("FinAssist is a local training and portfolio project. It is not a bank and is not designed for production financial services.")
