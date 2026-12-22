import os
import streamlit as st
import pandas as pd
from chatbot import ask
import os
from dataclasses import dataclass
st.title("AI")
bank = st.text_input("Bank:")
name = st.text_input("Name:")
last_name = st.text_input("Last Name:")
sort_code = st.text_input("Sort Code:")
account = st.text_input("Account:")

submit = st.form_submit_button("Login")

bank = st.text_input("Bank:")

Username = st.text_input(":") bank = st.text_input("Bank:") bank = st.text_input("Login:")

def chatbot(message):

    message = message()

    if "hello" in message:
        return "Welcome to AI"

    elif "balance" in message:
        return "Your demo balance is £5,000."

    elif "loan" in message:
        return "Please visit our loan services."

    elif "card" in message:
        return "How can I help with your bank card?"

    else:
        return "Sorry, I do not understand."


while True:

    message = input("You: ")

    if message.lower() == "exit":
        break

    print("AI:", chatbot(message))

    st.title("FinAssist Analytics")

col1, col2, col3 = st.columns(3)

col1.metric("Account Balance", "£15,000")
col2.metric("Monthly Income", "£5,000")
col3.metric("Monthly Expenses", "£2,000")

expenses = pd.DataFrame({
    "Category": [
        "Rent", "Shopping", "Transport",
        "Bills", "Entertainment"
    ],
    "Amount": [900, 400, 200, 300, 200]
})

fig = px.pie(
    expenses,
    names="Category",
    values="Amount",
    hole=0.5,
    title="Expense Breakdown"
)

fig.update_traces(
    textinfo="label+percent"
)

st.plotly_chart(fig)

col1, col2, col3 = st.columns(3)

col1.metric("Total Queries", 1250)
col2.metric("Resolved Queries", "92%")
col3.metric("Avg Response Time", "1.8s")

queries = pd.DataFrame({
    "Topic": [
        "Balance", "Loans", "Cards",
        "Transfers", "Other"
    ],
    "Queries": [450, 200, 300, 250, 50]
})

fig = px.bar(
    queries,
    x="Topic",
    y="Queries",
    color="Topic",
    title="Chatbot Query Analytics"
)

st.plotly_chart(fig)

