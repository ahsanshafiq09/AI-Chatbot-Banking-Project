import streamlit as st
import pandas as pd
import plotly.express as px
from banking import init_db, login, register, account, history, transact, money
from assistant import answer

st.set_page_config(page_title="FinAssist | Banking", page_icon="💳", layout="wide")
init_db()
st.markdown("""
<style>
.stApp {background:#f4f7fb;color:#152c42}
.block-container{max-width:1400px;padding-top:2rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:#0c2237}
[data-testid="stSidebar"] *{color:#eaf1f7}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#c4d6e5}
[data-testid="stMetric"]{background:white;padding:20px;border:1px solid #e0e7ef;border-radius:16px;box-shadow:0 3px 14px #203a5610}
[data-testid="stMetricLabel"]{color:#52697d}
[data-testid="stChatMessage"]{background:#fff;border:1px solid #e0e7ef;border-radius:14px;padding:13px}
.stButton button{border-radius:9px;font-weight:650}
.hero{border-radius:18px;padding:26px 30px;color:#fff;background:linear-gradient(115deg,#102c46,#116a79);margin-bottom:16px}
.hero p{color:#d8eaf4;font-size:15px;margin:5px 0 0}
.hero h1{color:white;font-size:30px;margin:0;padding:0}
</style>
""",unsafe_allow_html=True)

if "user_id" not in st.session_state: st.session_state.user_id=None
if "messages" not in st.session_state: st.session_state.messages=[]
if st.session_state.user_id is None:
    st.markdown('<div class="hero"><h1>FinAssist AI Banking</h1><p>Your personal banking assistant · Sandbox edition</p></div>',unsafe_allow_html=True)
    st.info("Training application only. All money is simulated; do not enter real banking credentials.")
    c1,c2,c3=st.columns([1,2,1])
    with c2:
        sign,create=st.tabs(["Sign in","Create account"])
        with sign:
            with st.form("login"):
                email=st.text_input("Email",value="demo@finassist.local")
                password=st.text_input("Password",value="DemoBank123!",type="password")
                submit=st.form_submit_button("Sign in",type="primary",use_container_width=True)
                if submit:
                    uid=login(email,password)
                    if uid:
                        st.session_state.user_id=uid
                        st.session_state.messages=[]
                        st.rerun()
                    else: st.error("Invalid email or password.")
            st.caption("The prefilled credentials are for the shared local demonstration account.")
        with create:
            with st.form("registration"):
                name=st.text_input("Full name")
                new_email=st.text_input("Email address")
                new_password=st.text_input("Password (10 or more characters)",type="password")
                if st.form_submit_button("Create demo account",type="primary"):
                    try:
                        st.session_state.user_id=register(name,new_email,new_password)
                        st.session_state.messages=[]
                        st.rerun()
                    except ValueError as e: st.error(str(e))
    st.stop()

uid=st.session_state.user_id
user=account(uid)
tx=history(uid)

with st.sidebar:
    st.title("FinAssist")
    st.caption("AI BANKING · SANDBOX")
    st.divider()
    st.write(user["name"])
    st.caption("Demo current account")
    st.code(user["account"],language=None)
    page=st.radio("Workspace",["Overview","Banking operations","Transactions","Analytics"],label_visibility="collapsed")
    st.divider()
    st.caption("Simulated GBP accounts only. No connection to a bank.")
    if st.button("Sign out",use_container_width=True):
        st.session_state.user_id=None
        st.session_state.messages=[]
        st.rerun()

st.markdown('<div class="hero"><h1>FinAssist AI Banking</h1><p>Manage your simulated account and explore your finances.</p></div>',unsafe_allow_html=True)
if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))
    
def metrics():
    a,b,c,d=st.columns(4)
    a.metric("Available balance",money(user["balance"]))
    b.metric("Total incoming",money(sum(t["amount"] for t in tx if t["amount"]>0)))
    c.metric("Total outgoing",money(-sum(t["amount"] for t in tx if t["amount"]<0)))
    d.metric("Transactions",len(tx))

def chat():
    st.subheader("AI banking assistant")
    st.caption("Offline AI intent classification · Answers use your recorded demo transactions.")
    if not st.session_state.messages:
        st.session_state.messages=[{"role":"assistant","content":"Welcome to FinAssist! Ask me about your balance, spending, income, transactions or banking operations."}]
    def ask(q):
        st.session_state.messages.extend([{"role":"user","content":q},{"role":"assistant","content":answer(q,user,tx)}])
    quick=st.columns(3)
    if quick[0].button("Check balance",use_container_width=True): ask("What is my balance?")
    if quick[1].button("Spending summary",use_container_width=True): ask("How much did I spend?")
    if quick[2].button("Recent transactions",use_container_width=True): ask("Show recent transactions")
    with st.container(height=330):
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]): st.markdown(msg["content"])
    with st.form("chat_prompt",clear_on_submit=True):
        q=st.text_input("Ask FinAssist",placeholder="How much money do I have?",label_visibility="collapsed",max_chars=500)
        if st.form_submit_button("Send message",type="primary") and q.strip():
            ask(q.strip())
            st.rerun()

def table():
    if not tx:
        st.info("No transactions yet. Make a simulated deposit to get started.")
        return
    df=pd.DataFrame(tx).iloc[::-1].copy()
    query=st.text_input("Search transactions",placeholder="Search description, category or type")
    kind=st.selectbox("Transaction type",["All"]+sorted(df.kind.unique().tolist()))
    if query.strip():
        df=df[df[["description","category","kind"]].astype(str).apply(lambda col:col.str.contains(query,case=False,regex=False)).any(axis=1)]
    if kind!="All": df=df[df.kind==kind]
    export=df.rename(columns={"amount":"amount_pence","balance_after":"balance_after_pence"})
    show=df.assign(amount=df.amount.map(money),balance_after=df.balance_after.map(money))
    st.dataframe(show.rename(columns={"date":"Date","kind":"Type","description":"Description","category":"Category","amount":"Amount","balance_after":"Balance after"}),hide_index=True,use_container_width=True)
    st.download_button("Export transactions (CSV)",export.to_csv(index=False).encode(),file_name="finassist_transactions.csv",mime="text/csv")

def charts():
    if not tx:
        st.info("Charts appear once you make transactions.")
        return
    df=pd.DataFrame(tx)
    df["Date"]=pd.to_datetime(df.date)
    df["Amount"]=df.amount/100
    df["Balance"]=df.balance_after/100
    df["Month"]=df.Date.dt.strftime("%Y-%m")
    df["Incoming"]=df.Amount.clip(lower=0)
    df["Outgoing"]=(-df.Amount).clip(lower=0)
    left,right=st.columns(2)
    with left:
        st.subheader("Cash flow")
        monthly=df.groupby("Month",as_index=False)[["Incoming","Outgoing"]].sum()
        fig=px.bar(monthly,x="Month",y=["Incoming","Outgoing"],barmode="group",color_discrete_sequence=["#0e928c","#ec9b47"],labels={"value":"GBP (£)","variable":"Cash flow"})
        fig.update_layout(legend_title_text="",margin=dict(l=8,r=8,t=12,b=8))
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.subheader("Spending by category")
        spend=df[df.Amount<0].assign(Spent=lambda x:-x.Amount).groupby("category",as_index=False).Spent.sum()
        if spend.empty: st.info("No outgoing transactions recorded.")
        else:
            fig=px.pie(spend,names="category",values="Spent",hole=.58,color_discrete_sequence=["#106d82","#24a89c","#e0a14d","#667fc1","#b777ae","#8ca0af"])
            fig.update_traces(textposition="inside",textinfo="percent")
            fig.update_layout(margin=dict(l=8,r=8,t=12,b=8))
            st.plotly_chart(fig,use_container_width=True)
    st.subheader("Account balance trend")
    daily=df.groupby("Date",as_index=False).Balance.last().sort_values("Date")
    fig=px.area(daily,x="Date",y="Balance",markers=True,color_discrete_sequence=["#087d8b"],labels={"Balance":"Balance (£)"})
    fig.update_layout(margin=dict(l=8,r=8,t=12,b=8))
    st.plotly_chart(fig,use_container_width=True)

def operations():
    st.subheader("Banking operations")
    st.info("These operations update your local demo account only.")
    kind=st.radio("Operation",["Deposit","Withdrawal","Transfer"],horizontal=True)
    with st.form("bank_operation"):
        amount=st.text_input("Amount (£)",placeholder="100.00")
        category="Other"
        dest=None
        desc=""
        if kind=="Transfer":
            dest=st.text_input("Recipient account number",placeholder="10000002")
            st.caption("Demo recipient: 10000002")
        else:
            desc=st.text_input("Description",max_chars=120)
            if kind=="Withdrawal": category=st.selectbox("Category",["Groceries","Housing","Transport","Bills","Lifestyle","Other"])
        confirmed=st.checkbox("I confirm this simulated transaction")
        if st.form_submit_button(f"Confirm {kind.lower()}",type="primary"):
            if not confirmed: st.warning("Please confirm before continuing.")
            else:
                try:
                    balance=transact(uid,kind,amount,desc,category,dest)
                    st.session_state.notice=f"{kind} successful. New balance: {money(balance)}."
                    st.rerun()
                except ValueError as e: st.error(str(e))

if page=="Overview":
    chat()
    st.divider()
    metrics()
    charts()
elif page=="Banking operations":
    metrics()
    operations()
elif page=="Transactions":
    metrics()
    st.subheader("Transaction history")
    table()
else:
    metrics()
    charts()
