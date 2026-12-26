"""Streamlit management dashboard and visual analytics."""
from datetime import date, datetime
from html import escape
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from analytics import report_months, shift_month, summarize, category_comparison, management_csv, waterfall
from banking import pounds

TEAL = "#087C72"
NAVY = "#183650"
CORAL = "#D9795C"
COLORS = [TEAL, "#558CCC", "#DBA64F", "#A681BE", "#E07B70", "#759CA2", "#B1B8C6", "#64868F", "#D69DB2", "#B3956A", "#7A8BB5"]

def chart(fig, height=325, **kwargs):
    fig.update_layout(
        template="plotly_white", paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        font=dict(family="Arial, sans-serif", color="#52687D", size=11),
        height=height, margin=dict(l=16, r=16, t=22, b=16),
        hoverlabel=dict(bgcolor="#153A4D",font_color="#FFFFFF"), **kwargs)
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#E6EDF2", zerolinecolor="#DCE6EB")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

def render_dashboard(account, transactions):
    current_month = date.today().strftime("%Y-%m")
    month_options = report_months(transactions)
    st.markdown(f"""<div class="hero"><div>
      <div class="small">Personal banking workspace</div>
      <h2>Financial overview</h2>
      <div class="sub">Welcome back, {escape(account["name"])} · GBP current account</div>
      </div><div class="right"><div class="small">Available balance</div>
      <div class="balance">{pounds(account["balance"])}</div></div></div>""", unsafe_allow_html=True)
    control, notes = st.columns([1,3], vertical_alignment="center")
    with control:
        month = st.selectbox("Reporting period", month_options, key="report_month",
                             format_func=lambda m: datetime.strptime(m,"%Y-%m").strftime("%B %Y"))
    selected = summarize(transactions, month)
    previous = summarize(transactions, shift_month(month, -1))
    with notes:
        st.caption("Month to date · prior month is a full month" if month == current_month else "Full-month reporting")
        st.caption(f"Simulated account ••{account['account_no'][-4:]} · Period closing balance {pounds(selected['closing'])}")
    metrics = [("Money in", selected["inflow"], "Incoming cash", TEAL),
               ("Money out", selected["outflow"], "Outgoing cash", CORAL),
               ("Net cash flow", selected["net"], "Inflow minus outflow", NAVY),
               ("Period closing balance", selected["closing"], "At selected period end", "#558CCC")]
    for col, (label,value,detail,colour) in zip(st.columns(4),metrics):
        with col:
            st.markdown(f'<div class="kpi" style="--accent:{colour}"><div class="label"><span class="dot"></span>{label}</div><div class="value">{pounds(value)}</div><div class="detail">{detail}</div></div>',unsafe_allow_html=True)
    st.subheader("Performance analytics")

    left, right = st.columns([3, 2], gap="medium")
    with left:
        with st.container(border=True):
            st.markdown("**Balance waterfall**")
            labels, measures, values, text_values = waterfall(selected)
            fig = go.Figure(go.Waterfall(
                x=labels, measure=measures, y=[v/100 for v in values],
                text=[pounds(v) for v in text_values], textposition="outside",
                connector={"line":{"color":"#A2B7C4"}},
                increasing={"marker":{"color":TEAL}},
                decreasing={"marker":{"color":CORAL}},
                totals={"marker":{"color":NAVY}},
                hovertemplate="%{x}: %{text}<extra></extra>"
            ))
            top = max(selected["opening"]+selected["inflow"],selected["opening"],selected["closing"],0)/100
            low = min(selected["opening"],selected["closing"],0)/100
            pad = max((top-low)*.15, 20)
            chart(fig, yaxis=dict(tickprefix="£",range=[low-pad*.3,top+pad]), showlegend=False, xaxis=dict(tickangle=-12))
    with right:
        with st.container(border=True):
            st.markdown("**Expense pie chart**")
            if selected["spend"]:
                pie = go.Figure(go.Pie(labels=[r["category"] for r in selected["spend"]],
                    values=[r["amount"]/100 for r in selected["spend"]], hole=.57,
                    marker=dict(colors=COLORS), textinfo="percent", sort=False,
                    hovertemplate="%{label}: £%{value:,.2f} (%{percent})<extra></extra>"))
                pie.add_annotation(text=f"{pounds(selected['outflow'])}<br><span style='font-size:10px'>Money out</span>",x=.5,y=.5,showarrow=False,font=dict(size=16,color=NAVY))
                chart(pie, legend=dict(orientation="h",y=-.08))
            else:
                st.info("No outgoing transactions for this period.")
    with st.container(border=True):
        st.markdown("**Six-month cash-flow trend**")
        periods = [shift_month(month,i) for i in range(-5,1)]
        reports = [summarize(transactions,p) for p in periods]
        bar = go.Figure([
            go.Bar(name="Money in", x=periods, y=[r["inflow"]/100 for r in reports],marker_color=TEAL),
            go.Bar(name="Money out", x=periods,y=[r["outflow"]/100 for r in reports],marker_color=CORAL),
            go.Scatter(name="Net flow",x=periods,y=[r["net"]/100 for r in reports],mode="lines+markers",line=dict(color=NAVY,width=3)),
        ])
        chart(bar, barmode="group",yaxis_tickprefix="£",xaxis=dict(type="category"),legend=dict(orientation="h",y=1.1))
    with st.container(border=True):
        st.markdown("**Monthly closing balances**")
        line = go.Figure(go.Scatter(x=periods,y=[r["closing"]/100 for r in reports],
            mode="lines+markers",fill="tozeroy",line=dict(color=TEAL,width=3),fillcolor="rgba(8,124,114,0.12)"))
        chart(line, height=245, yaxis_tickprefix="£",xaxis=dict(type="category"))

    st.subheader("Management intelligence")
    with st.container(border=True):
        a,b,c,d = st.columns(4)
        a.metric("Transactions",selected["transaction_count"])
        b.metric("Outgoing payments",selected["outgoing_count"])
        c.metric("Outflow / inflow",f"{selected['outflow_ratio']:.1%}" if selected["outflow_ratio"] is not None else "N/A")
        d.metric("Average outgoing payment",pounds(selected["average_outflow"]) if selected["average_outflow"] is not None else "N/A")
        st.markdown("**Management findings**")
        net = selected["net"]
        st.write(f"• Period cash flow: {pounds(net)} ({'net inflow' if net > 0 else 'net outflow' if net < 0 else 'balanced'}).")
        if selected["spend"]:
            top=selected["spend"][0]
            st.write(f"• Largest outgoing category: {top['category']} — {pounds(top['amount'])} ({top['share']:.1%} of outflows).")
        if previous["transaction_count"]:
            st.write(f"• Change versus prior month: money in {pounds(selected['inflow']-previous['inflow'])}; money out {pounds(selected['outflow']-previous['outflow'])}.")
        else:
            st.caption("No previous-month transactions available for comparison.")
        ledger_sum = sum(t["amount"] for t in transactions)
        if ledger_sum == account["balance"]:
            st.success("Ledger reconciliation: transaction total matches the live balance.")
        else:
            st.warning("Ledger reconciliation: transaction total differs from the live balance.")
        st.caption("Cash inflows and outflows include deposits, withdrawals and transfers; they are not accounting revenue or profit.")

    rows = category_comparison(selected, previous)
    if rows:
        with st.container(border=True):
            st.markdown("**Category variance analysis · Selected vs previous month**")
            df = pd.DataFrame([{"Category":r["category"],"Selected month (£)":r["amount"]/100,
                "Prior month (£)":r["prior"]/100,"Change (£)":r["change"]/100,
                "Share (%)":100*r["share"],"Payments":r["count"]} for r in rows])
            st.dataframe(df, hide_index=True, use_container_width=True, column_config={
                "Selected month (£)": st.column_config.NumberColumn(format="£%.2f"),
                "Prior month (£)": st.column_config.NumberColumn(format="£%.2f"),
                "Change (£)": st.column_config.NumberColumn(format="£%.2f"),
                "Share (%)": st.column_config.NumberColumn(format="%.1f%%")})
            category_bar = go.Figure([
                go.Bar(name="Selected month",x=df["Category"],y=df["Selected month (£)"],marker_color=TEAL),
                go.Bar(name="Prior month",x=df["Category"],y=df["Prior month (£)"],marker_color="#A3B5C5")])
            chart(category_bar,height=300,barmode="group",yaxis_tickprefix="£",legend=dict(orientation="h",y=1.1))
    st.download_button("Export management analysis (.csv)", management_csv(selected,previous),
                       file_name=f"finassist_management_{month}.csv", mime="text/csv")
