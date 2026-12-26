"""Original FinAssist visual system."""
import streamlit as st

def apply_styles():
    st.markdown("""
<style>
:root {--ink:#14273f;--muted:#60758b;--line:#dde7ee;--accent:#087f75;--soft:#f1f6f8;}
[data-testid="stAppViewContainer"] {background:#f1f5f8;}
.block-container {max-width:1440px;padding:2rem 2.5rem 3rem;}
[data-testid="stSidebar"] {background:#eaf1f5;border-right:1px solid #dce6eb;}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2{color:#183650;font-weight:700;}
[data-testid="stMetric"] {background:white;padding:1.05rem 1.15rem;border:1px solid #dde7ee;border-radius:15px;box-shadow:0 3px 12px rgba(25,52,74,.035);}
[data-testid="stMetricLabel"] {color:#60758b;}
[data-testid="stMetricValue"] {color:#14273f;font-weight:700;font-variant-numeric:tabular-nums;font-size:1.75rem;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:16px;background:#fff;border-color:#dde7ee;}
.brand {display:flex;align-items:center;gap:10px;color:#173650;font-weight:800;font-size:1.55rem;letter-spacing:-0.045em;}
.brand span {color:#087f75;}
.brand-symbol {display:grid;place-items:center;background:#087f75;border-radius:10px;width:38px;height:38px;color:#fff;font-size:1.1rem;letter-spacing:0;}
.muted {color:#60758b;font-size:.88rem;}
.demo {display:inline-flex;align-items:center;gap:7px;background:#e0f3ef;color:#086b60;border:1px solid #c6e7df;border-radius:30px;padding:.35rem .7rem;font-size:.78rem;font-weight:650;}
.demo::before {content:"";width:7px;height:7px;border-radius:50%;background:#19967f;}
.hero {background:linear-gradient(112deg,#17374e,#173f53 64%,#106c69);padding:1.55rem 1.8rem;color:white;border-radius:18px;display:flex;align-items:flex-end;justify-content:space-between;gap:20px;box-shadow:0 8px 23px #17374e18;}
.hero h2 {font-size:1.6rem;line-height:1.15;margin:0 0 .4rem;color:white;letter-spacing:-.04em;}
.hero .sub {font-size:.9rem;color:#c7e3e6;}
.hero .balance {font-size:clamp(1.75rem,3vw,2.7rem);font-weight:750;line-height:1.15;letter-spacing:-.045em;}
.hero .small {color:#d4ebef;font-size:.74rem;text-transform:uppercase;letter-spacing:.09em;margin-bottom:.3rem;}
.kpi {height:122px;background:white;border:1px solid #dde7ee;border-radius:15px;padding:15px 16px;box-sizing:border-box;box-shadow:0 3px 12px rgba(25,52,74,.04);}
.kpi .label {font-weight:600;color:#60758b;font-size:.79rem;}
.kpi .value {font-weight:750;color:#14273f;letter-spacing:-.035em;font-size:clamp(1.28rem,2.1vw,1.75rem);margin:.35rem 0 .1rem;}
.kpi .detail {color:#60758b;font-size:.72rem;}
.kpi .dot {display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--accent);margin-right:6px;}
[data-testid="stChatMessage"]{border-radius:13px;background:#f6f9fa;}
button[kind="primary"]{background:#087f75;color:white;border-color:#087f75;font-weight:650;}
button[kind="primary"]:hover{background:#066b63;border-color:#066b63;}
[data-testid="stHeadingWithActionElements"] h2,[data-testid="stHeadingWithActionElements"] h3{letter-spacing:-.027em;color:#183650;}
@media(max-width:760px){.block-container{padding:1rem .8rem 2rem;}.hero{display:block;padding:1.2rem;}.hero .right{margin-top:1rem;}.kpi{height:auto;min-height:105px;}}
</style>
""",unsafe_allow_html=True)
