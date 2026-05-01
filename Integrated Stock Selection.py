"""
AN INTEGRATED FRAMEWORK COMBINING FINANCIAL FACTORS,
MARKET FORECASTING, AND SENTIMENT INTELLIGENCE FOR ENHANCED STOCK SELECTION
Streamlit Dashboard — Jana Hajj Omar, MSBA Capstone 2026
"""

import re
import streamlit as st
import pandas as pd
import numpy as np
import pickle
import zipfile
import io
import os
import warnings
warnings.filterwarnings("ignore")

import ask_us_app
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Integrated Stock Framework",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f0f4ff 0%, #e8f0fe 50%, #f0f4ff 100%);
    border-right: 1px solid rgba(49,130,206,0.2);
}
[data-testid="stSidebar"] * { color: #1a202c !important; }
[data-testid="stSidebar"] .stRadio label { font-family:'DM Sans',sans-serif; font-size:0.88rem; letter-spacing:0.03em; color:#2d3748 !important; }
[data-testid="stSidebar"] p { color: #2d3748 !important; }
[data-testid="stSidebar"] span { color: #2d3748 !important; }
[data-testid="stFileUploaderFileName"] { color: #1a202c !important; }
[data-testid="stFileUploader"] label { color: #1a202c !important; }
[data-testid="stFileUploader"] p { color: #1a202c !important; }
.main { background: #f8fafc; }
.dash-title { font-family:'Syne',sans-serif; font-size:1.05rem; font-weight:800; color:#1a56a0; letter-spacing:0.04em; text-transform:uppercase; line-height:1.3; padding:1rem 0 0.5rem 0; }
.page-header { font-family:'Syne',sans-serif; font-size:1.9rem; font-weight:700; color:#1a202c; border-left:4px solid #3182ce; padding-left:1rem; margin-bottom:0.3rem; }
.page-sub { font-family:'DM Sans',sans-serif; font-size:0.92rem; color:#718096; padding-left:1.2rem; margin-bottom:1.5rem; }
.section-header { font-family:'Syne',sans-serif; font-size:1.15rem; font-weight:600; color:#2d3748; border-bottom:2px solid #e2e8f0; padding-bottom:0.4rem; margin:1.5rem 0 1rem 0; }
.metric-card { background:white; border-radius:12px; padding:1.1rem 1.3rem; border:1px solid #e2e8f0; box-shadow:0 1px 4px rgba(0,0,0,0.06); text-align:center; }
.metric-card .label { font-size:0.75rem; color:#718096; text-transform:uppercase; letter-spacing:0.06em; font-family:'DM Sans',sans-serif; font-weight:500; }
.metric-card .value { font-size:1.6rem; font-weight:700; font-family:'Syne',sans-serif; color:#1a202c; margin:0.2rem 0; }
.metric-card .delta { font-size:0.8rem; color:#48bb78; font-family:'DM Sans',sans-serif; }
.proc-banner { background:linear-gradient(135deg,#ebf8ff 0%,#e6fffa 100%); border:1px solid #bee3f8; border-left:4px solid #3182ce; border-radius:8px; padding:0.8rem 1.1rem; margin:0.8rem 0; font-size:0.84rem; color:#2c5282; font-family:'DM Sans',sans-serif; }
.insight-box { background:linear-gradient(135deg,#fffaf0 0%,#fff5f5 100%); border:1px solid #fbd38d; border-left:4px solid #ed8936; border-radius:8px; padding:0.9rem 1.1rem; margin:0.8rem 0; font-size:0.87rem; color:#744210; font-family:'DM Sans',sans-serif; }
.source-badge { display:inline-block; padding:0.25rem 0.7rem; border-radius:999px; font-size:0.75rem; font-weight:500; font-family:'DM Sans',sans-serif; margin:0.2rem 0.2rem; }
.badge-sec    { background:#ebf8ff; color:#2b6cb0; border:1px solid #bee3f8; }
.badge-yahoo  { background:#f0fff4; color:#276749; border:1px solid #9ae6b4; }
.badge-equity { background:#faf5ff; color:#553c9a; border:1px solid #d6bcfa; }
.sent-positive { color:#38a169; font-weight:700; }
.sent-negative { color:#e53e3e; font-weight:700; }
.sent-neutral  { color:#718096; font-weight:700; }
.divider-line { height:1px; background:linear-gradient(90deg,#3182ce22,#3182ce66,#3182ce22); margin:1.5rem 0; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════
TICKERS   = ["NVDA", "GOOGL", "AMZN", "AVGO"]
COMPANIES = {"NVDA":"Nvidia","GOOGL":"Google","AMZN":"Amazon","AVGO":"Broadcom"}
COLORS    = {"NVDA":"#76b900","GOOGL":"#4285F4","AMZN":"#FF9900","AVGO":"#CC0000"}
ALL_SHEETS = {
    'Apple':'AAPL','Microsoft':'MSFT','Nvidia':'NVDA','Google':'GOOGL',
    'Amazon':'AMZN','Meta':'META','Broadcom':'AVGO','Adobe':'ADBE',
    'Salesforce':'CRM','Oracle':'ORCL','Intel':'INTC','IBM':'IBM',
    'HP Inc':'HPQ','Western Digital':'WDC','Seagate':'STX'
}
TICKER_COLORS = ["#3182ce","#38a169","#dd6b20","#805ad5","#e53e3e","#2b6cb0",
                 "#d69e2e","#276749","#744210","#553c9a","#742a2a","#1a365d",
                 "#276749","#4a1d96","#7b341e"]

def hex_to_rgba(hex_color, alpha=0.15):
    h = hex_color.lstrip("#")
    r,g,b = int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)
    return f"rgba({r},{g},{b},{alpha})"

# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
def init_state():
    defaults = {
        "data_loaded": False,
        "arima": None, "lstm_base": None, "lstm_tuned": None, "rf": None,
        "arima_summary": None, "lstm_base_summary": None,
        "lstm_tuned_summary": None, "rf_summary": None,
        "stocks_df": None, "stocks_excel_bytes": None,
        "sent_equity": None, "sent_yahoo": None,
        "sent_sec": None, "sent_final": None,
        "chat_messages": [],
        "report_text": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ══════════════════════════════════════════════════════════════════════════════
# ZIP LOADER
# ══════════════════════════════════════════════════════════════════════════════
def find_in_zip(zf, patterns):
    """Find file in zip by basename pattern match."""
    for pat in patterns:
        for n in zf.namelist():
            if pat.lower() in os.path.basename(n).lower():
                return n
    return None

def load_pkl(zf, filename):
    """Load pkl by exact basename, handles subfolders."""
    for n in zf.namelist():
        if os.path.basename(n) == filename:
            with zf.open(n) as f:
                return pickle.load(f)
    return None

def load_excel_bytes(zf, patterns):
    name = find_in_zip(zf, patterns)
    if name:
        with zf.open(name) as f:
            return f.read()
    return None

def process_zip(uploaded_zip):
    raw  = uploaded_zip.read()
    zf   = zipfile.ZipFile(io.BytesIO(raw))

    # ── Model PKLs ────────────────────────────────────────────────────────────
    arima, lb, lt, rf = {}, {}, {}, {}
    for t in TICKERS:
        arima[t] = load_pkl(zf, f"{t}_arima.pkl")
        lb[t]    = load_pkl(zf, f"{t}_lstm_base.pkl")
        lt[t]    = load_pkl(zf, f"{t}_lstm_tuned.pkl")
        rf[t]    = load_pkl(zf, f"{t}_rf.pkl")

    a_sum  = load_pkl(zf, "arima_summary.pkl")
    lb_sum = load_pkl(zf, "lstm_base_summary.pkl")
    lt_sum = load_pkl(zf, "lstm_tuned_summary.pkl")
    rf_sum = load_pkl(zf, "rf_summary.pkl")

    # ── Stocks Excel ──────────────────────────────────────────────────────────
    stocks_bytes = load_excel_bytes(zf, ["stocks_data", "stocks data"])
    stocks_df = {}
    if stocks_bytes:
        xl = pd.ExcelFile(io.BytesIO(stocks_bytes))
        for sheet, ticker in ALL_SHEETS.items():
            try:
                df = xl.parse(sheet, parse_dates=["time"])
                df = df.dropna(axis=1, how="all")
                df.columns = df.columns.str.strip()
                df.columns = [c.replace("Reurn","Return") for c in df.columns]
                df = df.set_index("time").sort_index()
                stocks_df[ticker] = df
            except Exception:
                pass

    # ── Sentiment files ───────────────────────────────────────────────────────
    sent_equity, sent_yahoo, sent_sec, sent_final = {}, {}, {}, {}
    comp_map = {"NVDA":"Nvidia","GOOGL":"Google","AMZN":"Amazon","AVGO":"Broadcom"}

    for t in TICKERS:
        c = comp_map[t]

        # ── Equity Research Reports ───────────────────────────────────────────
        # Named: Sentiment_Results__{t}_.xlsx  OR  {t}_*equity*
        n = find_in_zip(zf, [
            f"Sentiment_Results__{t}_",
            f"{t}_Sentiment Results_equity",
            f"{t}_sentiment_results_equity",
            f"Sentiment_Results_{t}",
        ])
        if n:
            with zf.open(n) as f:
                sent_equity[t] = pd.read_excel(f)

        # ── Yahoo Finance News ────────────────────────────────────────────────
        # Named: {t}_{comp}_Yahoo_News_Sentiment.xlsx
        n = find_in_zip(zf, [
            f"{t}_{c}_Yahoo_News",
            f"{t}_Yahoo_News",
            f"Yahoo_News_{t}",
            f"{t}_Yahoo",
        ])
        if n:
            with zf.open(n) as f:
                sent_yahoo[t] = pd.read_excel(f)

        # ── SEC EDGAR Filings ─────────────────────────────────────────────────
        # Named: {t}_{comp}_Sentiment.xlsx (must NOT match Yahoo or equity)
        for candidate in zf.namelist():
            base = os.path.basename(candidate).lower()
            if (f"{t}_{c}_sentiment".lower() in base
                    and "yahoo" not in base
                    and "equity" not in base
                    and "results" not in base):
                with zf.open(candidate) as f:
                    sent_sec[t] = pd.read_excel(f)
                break

        # ── Final Aggregated Sentiment ────────────────────────────────────────
        # Named: Final_Sentiment_Results__{t}_.xlsx
        #     OR {t}_Final Sentiment Results_aggregate.xlsx
        n = find_in_zip(zf, [
            f"Final_Sentiment_Results__{t}_",
            f"Final_Sentiment_Results_{t}",
            f"{t}_Final Sentiment Results_aggregate",
            f"{t}_Final_Sentiment_Results_aggregate",
            f"Final Sentiment Results_{t}",
            f"Final_Sentiment_{t}",
        ])
        if n:
            with zf.open(n) as f:
                sent_final[t] = pd.read_excel(f, header=None)

    # ── Capstone Report (docx or txt) ─────────────────────────────────────────
    report_text = None
    report_name = find_in_zip(zf, ["capstone", "Jana_Hajj", "MSBA", "report", "201903888"])
    if report_name:
        try:
            with zf.open(report_name) as rf_file:
                raw_bytes = rf_file.read()
            base = os.path.basename(report_name).lower()
            if base.endswith(".docx"):
                try:
                    import docx as docx_lib
                    import io as _io
                    doc = docx_lib.Document(_io.BytesIO(raw_bytes))
                    report_text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
                except Exception:
                    report_text = raw_bytes.decode("utf-8", errors="ignore")
            elif base.endswith(".txt") or base.endswith(".md"):
                report_text = raw_bytes.decode("utf-8", errors="ignore")
            elif base.endswith(".pdf"):
                report_text = "[PDF detected — text extraction requires pdfplumber]"
        except Exception:
            report_text = None

    return dict(
        arima=arima, lstm_base=lb, lstm_tuned=lt, rf=rf,
        arima_summary=a_sum, lstm_base_summary=lb_sum,
        lstm_tuned_summary=lt_sum, rf_summary=rf_sum,
        stocks_df=stocks_df, stocks_excel_bytes=stocks_bytes,
        sent_equity=sent_equity, sent_yahoo=sent_yahoo,
        sent_sec=sent_sec, sent_final=sent_final,
        report_text=report_text,
    )

# ══════════════════════════════════════════════════════════════════════════════
# SENTIMENT PARSER
# ══════════════════════════════════════════════════════════════════════════════
def parse_final_sentiment(df_raw):
    """Parse Final_Sentiment_Results Excel (no header) into a clean dict."""
    r = {}
    try:
        for i, row in df_raw.iterrows():
            v0 = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else ""
            v1 = str(row.iloc[1]).strip() if pd.notna(row.iloc[1]) else ""
            if "Overall Sentiment"  == v0: r["overall"]  = v1
            elif "Avg Compound Score" == v0: r["compound"] = v1
            elif "Sentiment Strength" == v0: r["strength"] = v1
            elif "% Positive Signals" == v0: r["pct_pos"]  = v1
            elif "% Negative Signals" == v0: r["pct_neg"]  = v1
            elif "% Neutral Signals"  == v0: r["pct_neu"]  = v1
            elif "Total Items Scored" == v0: r["total"]    = v1
            elif "SEC EDGAR" in v0 and i >= 18:
                r["sec_n"]    = _cell(df_raw, i, 2)
                r["sec_comp"] = _cell(df_raw, i, 3)
                r["sec_pos"]  = _cell(df_raw, i, 4)
                r["sec_neg"]  = _cell(df_raw, i, 5)
                r["sec_neu"]  = _cell(df_raw, i, 6)
                r["sec_sent"] = _cell(df_raw, i, 7)
                r["sec_str"]  = _cell(df_raw, i, 8)
            elif "Yahoo Finance News" in v0 and i >= 18:
                r["yahoo_n"]    = _cell(df_raw, i, 2)
                r["yahoo_comp"] = _cell(df_raw, i, 3)
                r["yahoo_pos"]  = _cell(df_raw, i, 4)
                r["yahoo_neg"]  = _cell(df_raw, i, 5)
                r["yahoo_neu"]  = _cell(df_raw, i, 6)
                r["yahoo_sent"] = _cell(df_raw, i, 7)
                r["yahoo_str"]  = _cell(df_raw, i, 8)
            elif "Equity Research" in v0 and i >= 18:
                r["eq_n"]    = _cell(df_raw, i, 2)
                r["eq_comp"] = _cell(df_raw, i, 3)
                r["eq_pos"]  = _cell(df_raw, i, 4)
                r["eq_neg"]  = _cell(df_raw, i, 5)
                r["eq_neu"]  = _cell(df_raw, i, 6)
                r["eq_sent"] = _cell(df_raw, i, 7)
                r["eq_str"]  = _cell(df_raw, i, 8)
    except Exception:
        pass
    return r

def _cell(df, row, col):
    try:
        v = df.iloc[row, col]
        return str(v) if pd.notna(v) else "—"
    except Exception:
        return "—"

def safe_float_strength(v, default=0.0):
    """Parse strength values like '57.4 / 100' or '57.4'."""
    try:
        s = str(v).strip()
        m = re.match(r'^([+-]?[\d.]+)', s)
        return float(m.group(1)) if m else default
    except Exception:
        return default

def safe_float(v, default=0.0):
    try:
        return float(str(v).replace("+","").replace("%","").strip())
    except Exception:
        return default

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div class="dash-title">📊 Integrated Stock<br>Selection Framework</div>
    <div style="font-size:0.7rem;color:#4a5568;margin-bottom:1rem;">MSBA Capstone · AUB · Spring 2026</div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    uploaded_zip = st.file_uploader("📁 Upload Data ZIP", type=["zip"],
        help="ZIP containing all PKL, Excel and sentiment files")

    if uploaded_zip and not st.session_state["data_loaded"]:
        with st.spinner("Loading all data..."):
            try:
                data = process_zip(uploaded_zip)
                for k, v in data.items():
                    st.session_state[k] = v
                st.session_state["data_loaded"] = True
                st.success("✅ Data loaded!")
            except Exception as e:
                st.error(f"Error: {e}")

    if st.session_state["data_loaded"]:
        st.markdown('<div style="color:#68d391;font-size:0.8rem;">✅ Data ready</div>', unsafe_allow_html=True)

    st.markdown("---")
    page = st.radio("Navigation", [
        "🏛️  Business Framework",
        "📈  Data Visualization",
        "🔬  Factor Models & Forecasting",
        "🧠  Sentiment Analysis",
        "💾  Data Download",
        "💬  Ask Us",
    ], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("""
    <div style="font-size:0.72rem;color:#4a5568;line-height:1.6;">
    <strong style="color:#1a56a0;">Models</strong><br>
    CAPM · FF3 · FF5<br>ARIMA · LSTM Base<br>LSTM Tuned · Random Forest<br>FinBERT Sentiment<br><br>
    <strong style="color:#1a56a0;">Universe</strong><br>15 Stocks → 4 Selected<br>2015 – 2026
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def proc_banner(txt):
    st.markdown(f'<div class="proc-banner">⚙️ <strong>Processing & Cleaning:</strong> {txt}</div>', unsafe_allow_html=True)

def insight_box(txt):
    st.markdown(f'<div class="insight-box">💡 <strong>Insight:</strong> {txt}</div>', unsafe_allow_html=True)

def section(txt):
    st.markdown(f'<div class="section-header">{txt}</div>', unsafe_allow_html=True)

def divider():
    st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)

def metric_row(items):
    cols = st.columns(len(items))
    for col,(label,value,delta) in zip(cols,items):
        with col:
            st.markdown(f"""<div class="metric-card">
                <div class="label">{label}</div>
                <div class="value">{value}</div>
                <div class="delta">{delta}</div>
            </div>""", unsafe_allow_html=True)

def build_forecast_chart(ticker, data_dict, model_name, color, show_full=True):
    d = data_dict.get(ticker) if data_dict else None
    if not d:
        return go.Figure()
    try:
        hist_dates  = [pd.Timestamp(x) for x in d["hist_dates"]]
        hist_prices = list(d["hist_prices"])
        fc_dates    = [pd.Timestamp(x) for x in d["fc_dates"]]
        fc_prices   = list(d["fc_prices"])
        ci_lower    = list(d.get("ci_lower") or [])
        ci_upper    = list(d.get("ci_upper") or [])
    except Exception:
        return go.Figure()

    train_rmse = d.get("train_rmse")
    test_rmse  = d.get("test_rmse") or d.get("rmse")

    fig = go.Figure()
    hx = hist_dates if show_full else hist_dates[-252:]
    hy = hist_prices if show_full else hist_prices[-252:]

    fig.add_trace(go.Scatter(x=hx, y=hy, mode="lines", name="Historical",
                             line=dict(color="#4a5568", width=1.5)))

    if ci_lower and ci_upper and len(ci_lower) == len(fc_dates):
        fig.add_trace(go.Scatter(
            x=fc_dates + fc_dates[::-1],
            y=ci_upper + ci_lower[::-1],
            fill="toself", fillcolor=hex_to_rgba(color, 0.15),
            line=dict(width=0), name="90% CI"))

    fig.add_trace(go.Scatter(x=fc_dates, y=fc_prices, mode="lines",
                             name="Forecast", line=dict(color=color, width=2.5, dash="dash")))

    if hist_dates:
        fig.add_vline(x=hist_dates[-1], line_dash="dot", line_color="gray", line_width=1)

    fig.add_vrect(x0="2020-02-01", x1="2020-06-01", fillcolor="red", opacity=0.04, line_width=0)

    if train_rmse is not None:
        title_txt = (f"{COMPANIES.get(ticker,ticker)} ({ticker}) — {model_name}<br>"
                     f"<sup>Train RMSE: ${float(train_rmse):.2f} | Test RMSE: ${float(test_rmse):.2f}</sup>")
    else:
        title_txt = (f"{COMPANIES.get(ticker,ticker)} ({ticker}) — {model_name}<br>"
                     f"<sup>RMSE: ${float(test_rmse):.2f}</sup>")

    fig.update_layout(
        title=dict(text=title_txt, font=dict(size=13, color=color)),
        xaxis_title="Date", yaxis_title="Price (USD)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=9)),
        hovermode="x unified", plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=80, b=40, l=55, r=15), height=420,
        yaxis=dict(tickprefix="$", gridcolor="#f5f5f5"),
        xaxis=dict(gridcolor="#f5f5f5"),
    )
    return fig

def compute_capm_ff(stocks_df):
    try:
        import statsmodels.api as sm
        from statsmodels.stats.stattools import durbin_watson
    except ImportError:
        return None
    results = {}
    for sheet, ticker in ALL_SHEETS.items():
        df = stocks_df.get(ticker)
        if df is None: continue
        df = df[(df.index >= "2015-01-02") & (df.index <= "2026-02-27")]
        sig = lambda p: "✅" if p < 0.10 else "❌"
        try:
            y_col   = f"Excess Return {ticker}"
            capm_df = df[[y_col,"Excess Return S&P500"]].dropna()
            capm    = sm.OLS(capm_df[y_col], sm.add_constant(capm_df["Excess Return S&P500"])).fit()
            ff3_df  = df[[f"Excess Return {ticker} FF","Mkt-RF","SMB","HML"]].dropna()
            ff3     = sm.OLS(ff3_df[f"Excess Return {ticker} FF"],
                             sm.add_constant(ff3_df[["Mkt-RF","SMB","HML"]])).fit()
            ff5_df  = df[[f"Excess Return {ticker} FF","Mkt-RF (5ff)","SMB (5ff)",
                           "HML (5ff)","RMW (5ff)","CMA (5ff)"]].dropna()
            ff5     = sm.OLS(ff5_df[f"Excess Return {ticker} FF"],
                             sm.add_constant(ff5_df[["Mkt-RF (5ff)","SMB (5ff)",
                                                      "HML (5ff)","RMW (5ff)","CMA (5ff)"]])).fit()
            results[ticker] = {
                "Company":sheet,
                "CAPM_Alpha":round(capm.params["const"],6),
                "CAPM_Alpha_Sig":sig(capm.pvalues["const"]),
                "CAPM_Beta":round(capm.params["Excess Return S&P500"],4),
                "CAPM_Beta_Sig":sig(capm.pvalues["Excess Return S&P500"]),
                "CAPM_AdjR2":round(capm.rsquared_adj,4),
                "CAPM_DW":round(durbin_watson(capm.resid),4),
                "FF3_Alpha":round(ff3.params["const"],6),
                "FF3_Alpha_Sig":sig(ff3.pvalues["const"]),
                "FF3_Beta_Mkt":round(ff3.params["Mkt-RF"],4),
                "FF3_Beta_Mkt_Sig":sig(ff3.pvalues["Mkt-RF"]),
                "FF3_Beta_SMB":round(ff3.params["SMB"],4),
                "FF3_Beta_SMB_Sig":sig(ff3.pvalues["SMB"]),
                "FF3_Beta_HML":round(ff3.params["HML"],4),
                "FF3_Beta_HML_Sig":sig(ff3.pvalues["HML"]),
                "FF3_AdjR2":round(ff3.rsquared_adj,4),
                "FF5_Alpha":round(ff5.params["const"],6),
                "FF5_Alpha_Sig":sig(ff5.pvalues["const"]),
                "FF5_Beta_Mkt":round(ff5.params["Mkt-RF (5ff)"],4),
                "FF5_Beta_SMB":round(ff5.params["SMB (5ff)"],4),
                "FF5_Beta_HML":round(ff5.params["HML (5ff)"],4),
                "FF5_Beta_RMW":round(ff5.params["RMW (5ff)"],4),
                "FF5_Beta_CMA":round(ff5.params["CMA (5ff)"],4),
                "FF5_AdjR2":round(ff5.rsquared_adj,4),
            }
        except Exception:
            continue
    return results

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — BUSINESS FRAMEWORK
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏛️  Business Framework":
    st.markdown('<div class="page-header">Business Framework & Methodology</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">An Integrated Multi-Layer Approach to Evidence-Based Stock Selection</div>', unsafe_allow_html=True)

    proc_banner("All input data underwent rigorous cleaning: missing value imputation, date standardization, "
                "outlier detection, log-return transformation, and alignment of factor data with pricing series.")

    divider()
    section("📐 The Three-Layer Integrated Framework")

    fig = go.Figure()
    fig.add_shape(type="rect",x0=0,y0=0,x1=10,y1=10,fillcolor="#f8fafc",line_color="#e2e8f0")

    layers = [
        (0.3,5.5,3.0,9.2,"#1a365d","#ebf8ff","LAYER 1","Factor-Based Assessment",
         ["CAPM (Market Risk Exposure)","Fama-French 3-Factor","Fama-French 5-Factor"]),
        (3.7,5.5,6.4,9.2,"#1a365d","#f0fff4","LAYER 2","Forecasting Layer",
         ["ARIMA (Linear Trends)","LSTM (Nonlinear Patterns)","Random Forest (ML)","Forecast Validation (RMSE, MAE)"]),
        (7.1,5.5,9.7,9.2,"#1a365d","#faf5ff","LAYER 3","Sentiment Intelligence",
         ["Yahoo Finance News","SEC 10-K/10-Q MD&A","FinBERT Sentiment Scores"]),
    ]
    lc = ["#3182ce","#38a169","#805ad5"]
    for i,(x0,y0,x1,y1,tc,bg,ltag,title,items) in enumerate(layers):
        fig.add_shape(type="rect",x0=x0,y0=y0,x1=x1,y1=y1,fillcolor=bg,line_color=lc[i],line_width=2)
        fig.add_annotation(x=(x0+x1)/2,y=y1-0.3,text=f"<b>{ltag}</b>",font=dict(size=10,color=lc[i]),showarrow=False)
        fig.add_annotation(x=(x0+x1)/2,y=y1-0.7,text=f"<b>{title}</b>",font=dict(size=12,color="#1a202c"),showarrow=False)
        for j,item in enumerate(items):
            iy = y1-1.4-j*0.7
            fig.add_shape(type="rect",x0=x0+0.15,y0=iy-0.25,x1=x1-0.15,y1=iy+0.25,fillcolor="white",line_color=lc[i],line_width=1)
            fig.add_annotation(x=(x0+x1)/2,y=iy,text=item,font=dict(size=10,color="#2d3748"),showarrow=False)

    fig.add_shape(type="rect",x0=2.5,y0=1.2,x1=7.5,y1=2.8,fillcolor="#1a365d",line_color="#3182ce",line_width=2)
    fig.add_annotation(x=5,y=2.3,text="<b>INTEGRATED STOCK SELECTION DECISION</b>",font=dict(size=12,color="white"),showarrow=False)
    fig.add_annotation(x=5,y=1.8,text="Factor Screening → Predictive Forecasting → Sentiment Validation",font=dict(size=10,color="#90cdf4"),showarrow=False)
    for ax_ in [1.65,5.05,8.4]:
        fig.add_shape(type="line",x0=ax_,y0=5.5,x1=ax_,y1=2.8,line=dict(color="#3182ce",width=2,dash="dot"))
    fig.add_shape(type="rect",x0=3.2,y0=9.3,x1=6.8,y1=10,fillcolor="#1a365d",line_color="#63b3ed",line_width=2)
    fig.add_annotation(x=5,y=9.65,text="<b>INTEGRATED STOCK SELECTION</b>",font=dict(size=12,color="white"),showarrow=False)
    for lx in [1.65,5.05,8.4]:
        fig.add_shape(type="line",x0=5,y0=9.3,x1=lx,y1=9.2,line=dict(color="#63b3ed",width=1.5))
    fig.update_layout(showlegend=False,height=480,margin=dict(l=10,r=10,t=10,b=10),
                      xaxis=dict(visible=False,range=[0,10]),yaxis=dict(visible=False,range=[0.5,10.3]),
                      plot_bgcolor="#f8fafc",paper_bgcolor="#f8fafc")
    st.plotly_chart(fig, use_container_width=True)

    divider()
    section("🎯 Why This Framework Matters")
    c1,c2,c3 = st.columns(3)
    cards = [
        (c1,"#3182ce","#bee3f8","📊 For Investors",
         "Traditional single-model approaches leave alpha on the table. This framework combines "
         "<strong>risk-adjusted factor screening</strong> with <strong>price forecasting</strong> and "
         "<strong>sentiment signals</strong> to identify stocks where quantitative strength, predictive "
         "momentum, and market narrative all align — dramatically improving signal confidence."),
        (c2,"#38a169","#c6f6d5","🏦 For Analysts",
         "Equity analysts benefit from a <strong>structured, reproducible filtration process</strong> "
         "that moves from a 15-stock universe to high-conviction candidates using statistically rigorous "
         "CAPM and Fama-French factor exposures. Walk-forward validated forecasting models then provide "
         "defensible price trajectories with FinBERT sentiment as behavioral overlay."),
        (c3,"#805ad5","#e9d8fd","🎓 For Academics",
         "The framework contributes a novel <strong>multimodal integration design</strong> combining "
         "classical financial econometrics (CAPM, FF3, FF5) with modern machine learning (LSTM, RF) "
         "and NLP-driven sentiment analysis (FinBERT). Each layer is independently walk-forward validated, "
         "providing an interpretable and academically defensible methodology."),
    ]
    for col, color, bg, title, desc in cards:
        with col:
            st.markdown(f"""<div style="background:white;border-radius:12px;padding:1.3rem;
                border:1px solid {bg};border-top:4px solid {color};min-height:260px;">
                <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:700;
                    color:#1a365d;margin-bottom:0.8rem;">{title}</div>
                <div style="font-size:0.86rem;color:#4a5568;line-height:1.7;">{desc}</div>
            </div>""", unsafe_allow_html=True)

    divider()
    section("🔬 Step-by-Step Methodology")
    steps = [
        ("01","#3182ce","Universe Construction",
         "Assembled 15 large-cap U.S. technology stocks from 2015–2026 using daily price data, S&P 500 returns, and Fama-French factor data."),
        ("02","#38a169","Factor-Based Screening",
         "CAPM, FF3, and FF5 regressions run on all 15 stocks. Four stocks selected based on significant positive alpha and factor exposures: NVDA, GOOGL, AMZN, AVGO."),
        ("03","#dd6b20","Predictive Forecasting",
         "ARIMA, LSTM Base, LSTM Tuned, and Random Forest deployed on the 4 selected stocks. All validated via 11-fold walk-forward cross-validation."),
        ("04","#805ad5","Sentiment Intelligence",
         "FinBERT applied to SEC 10-K/10-Q MD&A, Yahoo Finance news, and equity research reports (Morningstar, DBS, Bank of America). Compound scores aggregated per stock."),
        ("05","#1a365d","Integrated Decision",
         "All three layers synthesized. Selected stocks demonstrate consistent alignment across factor strength, predictive signals, and sentiment dynamics."),
    ]
    for num,color,title,desc in steps:
        st.markdown(f"""<div style="display:flex;gap:1rem;margin-bottom:0.9rem;background:white;
            border-radius:10px;padding:1rem;border:1px solid #e2e8f0;border-left:4px solid {color};">
            <div style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;
                color:{color};opacity:0.3;min-width:2.5rem;">{num}</div>
            <div>
                <div style="font-family:'Syne',sans-serif;font-weight:700;color:#1a202c;margin-bottom:0.3rem;">{title}</div>
                <div style="font-size:0.87rem;color:#4a5568;line-height:1.6;">{desc}</div>
            </div>
        </div>""", unsafe_allow_html=True)

    divider()
    section("📊 Framework at a Glance")
    metric_row([
        ("Stocks in Universe","15","Large-cap U.S. technology"),
        ("Stocks Selected","4","NVDA · GOOGL · AMZN · AVGO"),
        ("Years of Data","11","2015 – 2026"),
        ("Models Deployed","4","ARIMA · LSTM×2 · RF"),
        ("Sentiment Sources","3","SEC · Yahoo · Equity Research"),
        ("Validation Folds","11","Walk-forward cross-validation"),
    ])

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — DATA VISUALIZATION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📈  Data Visualization":
    st.markdown('<div class="page-header">Data Visualization</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Exploratory analysis of all 15 stocks — 2015 to 2026</div>', unsafe_allow_html=True)

    if not st.session_state["data_loaded"] or not st.session_state["stocks_df"]:
        st.info("📁 Please upload the data ZIP file using the sidebar.")
        st.stop()

    proc_banner("Raw price data cleaned: forward-fill for missing trading days, removal of zero-price rows, "
                "daily return computation via log-difference, alignment to common trading calendar.")

    stocks_df = st.session_state["stocks_df"]

    prices_df = pd.DataFrame({t: stocks_df[t][t] for t in ALL_SHEETS.values()
                               if t in stocks_df and t in stocks_df[t].columns}).dropna(how="all")

    returns_df = pd.DataFrame()
    for sheet, ticker in ALL_SHEETS.items():
        if ticker not in stocks_df: continue
        df = stocks_df[ticker]
        ret_cols = [c for c in df.columns if "daily return" in c.lower() and "s&p" not in c.lower()]
        if ret_cols:
            returns_df[ticker] = df[ret_cols[0]]

    sp_price  = stocks_df.get("AAPL", pd.DataFrame()).get("S&P500", pd.Series())
    sp_return = stocks_df.get("AAPL", pd.DataFrame()).get("Daily return S&P500", pd.Series())

    tab1,tab2,tab3,tab4,tab5,tab6,tab7 = st.tabs([
        "📈 Normalized Prices","🗓️ Annual Returns","⚖️ Risk vs Return",
        "🔗 Correlation","📉 Rolling Volatility","🏆 Sharpe Ratio","📊 Drawdown"])

    with tab1:
        section("Normalized Price Performance — All 15 Stocks vs S&P 500")
        st.caption("Base = 100 on January 2, 2015")
        fig = go.Figure()
        if not prices_df.empty:
            normed = prices_df.div(prices_df.iloc[0]).mul(100)
            for i,ticker in enumerate(normed.columns):
                fig.add_trace(go.Scatter(x=normed.index, y=normed[ticker], mode="lines",
                    name=ticker, line=dict(color=TICKER_COLORS[i],
                    width=2.5 if ticker in TICKERS else 1.0),
                    opacity=1.0 if ticker in TICKERS else 0.55))
            if not sp_price.empty:
                sp_n = sp_price / sp_price.iloc[0] * 100
                fig.add_trace(go.Scatter(x=sp_n.index,y=sp_n,mode="lines",name="S&P 500",
                    line=dict(color="black",width=3,dash="dash")))
        fig.add_hline(y=100,line_dash="dot",line_color="gray",line_width=1)
        fig.add_vrect(x0="2020-02-01",x1="2020-06-01",fillcolor="red",opacity=0.05,line_width=0,
                      annotation_text="COVID-19",annotation_position="top left")
        fig.update_layout(height=500,hovermode="x unified",yaxis_title="Rebased Price (Jan 2015=100)",
            xaxis_title="Date",legend=dict(orientation="h",yanchor="bottom",y=-0.3),
            plot_bgcolor="white",paper_bgcolor="white",
            yaxis=dict(gridcolor="#f5f5f5"),xaxis=dict(gridcolor="#f5f5f5"))
        st.plotly_chart(fig, use_container_width=True)
        insight_box("NVDA leads all stocks with extraordinary total returns since 2015. "
                    "All 4 selected stocks significantly outperformed the S&P 500 benchmark.")

    with tab2:
        section("Annual Return Heatmap — All 15 Stocks")
        if not returns_df.empty:
            annual = (returns_df.add(1).groupby(returns_df.index.year).prod().sub(1).mul(100))
            fig = px.imshow(annual.T, color_continuous_scale="RdYlGn",
                            color_continuous_midpoint=0, text_auto=".0f", aspect="auto")
            fig.update_traces(textfont_size=9)
            fig.update_layout(height=480, xaxis_title="Year",
                               coloraxis_colorbar=dict(title="Return %"),
                               plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
            insight_box("2022 was near-universal down year. NVDA's 2023 recovery stands as "
                        "the standout single-year performance in the universe.")

    with tab3:
        section("Risk vs Return Scatter — All 15 Stocks (Annualized)")
        if not returns_df.empty:
            ann_ret = returns_df.mean()*252*100
            ann_vol = returns_df.std()*np.sqrt(252)*100
            sharpe  = ann_ret/ann_vol
            sp_r = sp_return.mean()*252*100 if not sp_return.empty else 0
            sp_v = sp_return.std()*np.sqrt(252)*100 if not sp_return.empty else 0
            fig = go.Figure()
            for ticker in ann_ret.index:
                i = list(ALL_SHEETS.values()).index(ticker) if ticker in list(ALL_SHEETS.values()) else 0
                is_sel = ticker in TICKERS
                fig.add_trace(go.Scatter(
                    x=[ann_vol[ticker]], y=[ann_ret[ticker]], mode="markers+text",
                    name=ticker,
                    marker=dict(size=18 if is_sel else 10,
                                color=COLORS.get(ticker, TICKER_COLORS[i]),
                                symbol="star" if is_sel else "circle",
                                line=dict(width=2 if is_sel else 1, color="white")),
                    text=[f"⭐{ticker}" if is_sel else ticker],
                    textposition="top center",
                    textfont=dict(size=11 if is_sel else 9,
                                  color=COLORS.get(ticker, TICKER_COLORS[i])),
                    showlegend=is_sel))
            fig.add_trace(go.Scatter(x=[sp_v],y=[sp_r],mode="markers+text",name="S&P 500",
                marker=dict(size=16,color="black",symbol="star"),
                text=["S&P 500"],textposition="top center",textfont=dict(size=10,color="black")))
            fig.add_hline(y=0,line_dash="dot",line_color="gray",line_width=1)
            fig.update_layout(height=500,xaxis_title="Annualized Volatility (%) → Higher=Riskier",
                yaxis_title="Annualized Return (%)",
                plot_bgcolor="white",paper_bgcolor="white",
                yaxis=dict(gridcolor="#f5f5f5"),xaxis=dict(gridcolor="#f5f5f5"))
            st.plotly_chart(fig, use_container_width=True)
            insight_box("The 4 selected stocks (★) cluster in the top-right quadrant — "
                        "higher risk but substantially higher returns.")

    with tab4:
        section("Pairwise Correlation of Daily Returns")
        if not returns_df.empty:
            corr = returns_df.corr()
            mask = np.tril(np.ones_like(corr,dtype=bool))
            fig = px.imshow(corr.where(mask),color_continuous_scale="RdBu_r",
                            zmin=0,zmax=1,text_auto=".2f",aspect="auto")
            fig.update_traces(textfont_size=8)
            fig.update_layout(height=560,
                coloraxis_colorbar=dict(title="Correlation"),
                plot_bgcolor="white",paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)

    with tab5:
        section("Rolling 30-Day Annualized Volatility — All 15 Stocks")
        if not returns_df.empty:
            roll_vol = returns_df.rolling(30).std()*np.sqrt(252)*100
            fig = go.Figure()
            for i,ticker in enumerate(roll_vol.columns):
                fig.add_trace(go.Scatter(x=roll_vol.index,y=roll_vol[ticker],mode="lines",
                    name=ticker,line=dict(color=TICKER_COLORS[i],
                    width=2.5 if ticker in TICKERS else 1.0),
                    opacity=1.0 if ticker in TICKERS else 0.5))
            fig.add_vrect(x0="2020-02-20",x1="2020-04-30",fillcolor="red",opacity=0.07,
                          line_width=0,annotation_text="COVID Crash")
            fig.add_vrect(x0="2022-01-01",x1="2022-12-31",fillcolor="orange",opacity=0.07,
                          line_width=0,annotation_text="2022 Bear Market")
            fig.update_layout(height=480,hovermode="x unified",
                yaxis_title="Annualized Volatility (%)",xaxis_title="Date",
                legend=dict(orientation="h",yanchor="bottom",y=-0.3),
                plot_bgcolor="white",paper_bgcolor="white",
                yaxis=dict(gridcolor="#f5f5f5",ticksuffix="%"),xaxis=dict(gridcolor="#f5f5f5"))
            st.plotly_chart(fig, use_container_width=True)

    with tab6:
        section("Sharpe Ratio Ranking — All 15 Stocks")
        if not returns_df.empty:
            rf_series = pd.Series(0.0,index=returns_df.index)
            try:
                rf_df = stocks_df.get("AAPL")
                if rf_df is not None and "RF" in rf_df.columns:
                    rf_series = rf_df["RF"].reindex(returns_df.index).fillna(0)
            except Exception: pass
            sharpe_vals = {}
            for ticker in returns_df.columns:
                ret = returns_df[ticker].dropna()
                rf_a = rf_series.reindex(ret.index).fillna(0)
                excess = ret - rf_a
                sr = (excess.mean()/excess.std())*np.sqrt(252) if excess.std()>0 else 0
                sharpe_vals[ticker] = round(sr,3)
            sharpe_s = pd.Series(sharpe_vals).sort_values()
            sp_sharpe = 0
            if not sp_return.empty:
                sp_exc = sp_return - rf_series.reindex(sp_return.index).fillna(0)
                sp_sharpe = (sp_exc.mean()/sp_exc.std())*np.sqrt(252)
            bar_colors = [COLORS.get(t,"#38a169") if t in TICKERS
                          else ("#48bb78" if v>=sp_sharpe else "#fc8181")
                          for t,v in sharpe_s.items()]
            fig = go.Figure(go.Bar(y=sharpe_s.index,x=sharpe_s.values,orientation="h",
                marker_color=bar_colors,text=[f"{v:.2f}" for v in sharpe_s.values],
                textposition="outside"))
            fig.add_vline(x=sp_sharpe,line_dash="dash",line_color="black",line_width=2,
                annotation_text=f"S&P 500 ({sp_sharpe:.2f})",annotation_position="top right")
            fig.update_layout(height=480,xaxis_title="Sharpe Ratio",
                plot_bgcolor="white",paper_bgcolor="white",xaxis=dict(gridcolor="#f5f5f5"))
            st.plotly_chart(fig, use_container_width=True)
            insight_box("All 4 selected stocks outperform the S&P 500 on a risk-adjusted basis.")

    with tab7:
        section("Drawdown from Peak — All 15 Stocks")
        def compute_dd(s):
            peak = s.expanding().max()
            return (s/peak-1)*100
        if not prices_df.empty:
            fig = make_subplots(rows=3,cols=5,subplot_titles=list(prices_df.columns),
                                shared_xaxes=True,shared_yaxes=True)
            for idx,ticker in enumerate(prices_df.columns):
                r=idx//5+1; c=idx%5+1
                dd = compute_dd(prices_df[ticker].dropna())
                fig.add_trace(go.Scatter(x=dd.index,y=dd,mode="lines",fill="tozeroy",
                    fillcolor=hex_to_rgba(TICKER_COLORS[idx],0.25),
                    line=dict(color=TICKER_COLORS[idx],width=1.2),
                    name=ticker,showlegend=False),row=r,col=c)
                fig.add_annotation(x=dd.index[len(dd)//5],y=dd.min()+3,
                    text=f"Max: {dd.min():.0f}%",font=dict(size=8,color="red"),
                    showarrow=False,row=r,col=c)
            fig.update_layout(height=580,plot_bgcolor="white",paper_bgcolor="white")
            fig.update_yaxes(ticksuffix="%",gridcolor="#f5f5f5")
            fig.update_xaxes(gridcolor="#f5f5f5")
            st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — FACTOR MODELS & FORECASTING
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔬  Factor Models & Forecasting":
    st.markdown('<div class="page-header">Factor Models & Forecasting</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">CAPM · FF3 · FF5 → Stock Filtration → ARIMA · LSTM Base · LSTM Tuned · Random Forest</div>', unsafe_allow_html=True)

    if not st.session_state["data_loaded"] or not st.session_state["stocks_df"]:
        st.info("📁 Please upload the data ZIP file using the sidebar.")
        st.stop()

    proc_banner("Regression inputs cleaned: missing factor data rows dropped, date range 2015-01-02 → 2026-02-27, "
                "excess returns = stock return minus risk-free rate. OLS with Durbin-Watson diagnostics. "
                "Forecasting models use walk-forward 11-fold validation with train/test RMSE tracking.")

    stocks_df = st.session_state["stocks_df"]

    with st.spinner("Running CAPM, FF3, FF5 regressions on all 15 stocks..."):
        master_results = compute_capm_ff(stocks_df)

    if not master_results:
        st.error("Could not compute factor model results. Ensure statsmodels is installed.")
        st.stop()

    # ── All 15 stocks ──────────────────────────────────────────────────────────
    section("📋 All 15 Stocks — Factor Model Results")

    model_tab = st.radio("Select Model", ["CAPM","Fama-French 3-Factor","Fama-French 5-Factor"],
                         horizontal=True, key="model_select")

    rows = []
    for ticker, res in master_results.items():
        if model_tab == "CAPM":
            rows.append({"Ticker":ticker,"Company":res["Company"],
                "Alpha":f"{res['CAPM_Alpha']:.6f}","Alpha Sig":res["CAPM_Alpha_Sig"],
                "β Market":f"{res['CAPM_Beta']:.4f}","β Mkt Sig":res["CAPM_Beta_Sig"],
                "Adj. R²":f"{res['CAPM_AdjR2']:.4f}","D-W":f"{res['CAPM_DW']:.3f}",
                "Selected":"⭐" if ticker in TICKERS else ""})
        elif model_tab == "Fama-French 3-Factor":
            rows.append({"Ticker":ticker,"Company":res["Company"],
                "Alpha":f"{res['FF3_Alpha']:.6f}","Alpha Sig":res["FF3_Alpha_Sig"],
                "β Mkt-RF":f"{res['FF3_Beta_Mkt']:.4f}","β Mkt Sig":res["FF3_Beta_Mkt_Sig"],
                "β SMB":f"{res['FF3_Beta_SMB']:.4f}","β SMB Sig":res["FF3_Beta_SMB_Sig"],
                "β HML":f"{res['FF3_Beta_HML']:.4f}","β HML Sig":res["FF3_Beta_HML_Sig"],
                "Adj. R²":f"{res['FF3_AdjR2']:.4f}",
                "Selected":"⭐" if ticker in TICKERS else ""})
        else:
            rows.append({"Ticker":ticker,"Company":res["Company"],
                "Alpha":f"{res['FF5_Alpha']:.6f}","Alpha Sig":res["FF5_Alpha_Sig"],
                "β Mkt-RF":f"{res['FF5_Beta_Mkt']:.4f}","β SMB":f"{res['FF5_Beta_SMB']:.4f}",
                "β HML":f"{res['FF5_Beta_HML']:.4f}","β RMW":f"{res['FF5_Beta_RMW']:.4f}",
                "β CMA":f"{res['FF5_Beta_CMA']:.4f}","Adj. R²":f"{res['FF5_AdjR2']:.4f}",
                "Selected":"⭐" if ticker in TICKERS else ""})

    df_table = pd.DataFrame(rows)
    st.dataframe(df_table.style.apply(
        lambda row: ["background-color:#fffde7;font-weight:600;"
                     if row.get("Selected")=="⭐" else "" for _ in row], axis=1),
        use_container_width=True, height=450)

    # Alpha bar
    key = "CAPM" if model_tab=="CAPM" else ("FF3" if "3" in model_tab else "FF5")
    alphas = {t: master_results[t][f"{key}_Alpha"] for t in master_results}
    bar_colors = [COLORS.get(t,"#3182ce") if t in TICKERS
                  else ("#48bb78" if v>0 else "#fc8181") for t,v in alphas.items()]
    fig_alpha = go.Figure(go.Bar(x=list(alphas.keys()),y=list(alphas.values()),
        marker_color=bar_colors,text=[f"{v:.4f}" for v in alphas.values()],textposition="outside"))
    fig_alpha.add_hline(y=0,line_dash="dot",line_color="gray")
    fig_alpha.update_layout(title=f"Alpha Estimates — {model_tab}",height=300,
        yaxis_title="Alpha",plot_bgcolor="white",paper_bgcolor="white",
        yaxis=dict(gridcolor="#f5f5f5"),margin=dict(t=40,b=40))
    st.plotly_chart(fig_alpha, use_container_width=True)

    insight_box("Stars (⭐) mark the 4 selected stocks: NVDA, GOOGL, AMZN, AVGO — all exhibit "
                "significant positive alpha, indicating systematic outperformance beyond market risk.")
    divider()

    # ── 4 Stock deep dive ──────────────────────────────────────────────────────
    section("🔍 Deep Dive — Selected 4 Stocks")
    sel = st.selectbox("Choose a stock:", TICKERS,
                       format_func=lambda t:f"{COMPANIES[t]} ({t})", key="factor_ticker")
    res = master_results.get(sel, {})
    color = COLORS[sel]

    c1,c2,c3,c4 = st.columns(4)
    for col, label, val, delta in [
        (c1,"CAPM Alpha",f"{res.get('CAPM_Alpha',0):.6f}",f"{res.get('CAPM_Alpha_Sig','❌')} at 10% level"),
        (c2,"CAPM Beta", f"{res.get('CAPM_Beta',0):.4f}", "Market sensitivity"),
        (c3,"CAPM Adj. R²",f"{res.get('CAPM_AdjR2',0):.4f}","Explanatory power"),
        (c4,"Durbin-Watson",f"{res.get('CAPM_DW',0):.3f}","~2.0 = No autocorrelation"),
    ]:
        with col:
            st.markdown(f"""<div class="metric-card">
                <div class="label">{label}</div>
                <div class="value" style="color:{color};font-size:1.3rem;">{val}</div>
                <div class="delta">{delta}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        section("FF3 Factor Loadings")
        ff3_data = {"Factor":["Alpha","β Mkt-RF","β SMB","β HML"],
            "Coefficient":[res.get("FF3_Alpha",0),res.get("FF3_Beta_Mkt",0),
                           res.get("FF3_Beta_SMB",0),res.get("FF3_Beta_HML",0)],
            "Significant":[res.get("FF3_Alpha_Sig","❌"),res.get("FF3_Beta_Mkt_Sig","❌"),
                           res.get("FF3_Beta_SMB_Sig","❌"),res.get("FF3_Beta_HML_Sig","❌")]}
        st.dataframe(pd.DataFrame(ff3_data), use_container_width=True, hide_index=True)
        st.caption(f"FF3 Adj. R² = {res.get('FF3_AdjR2',0):.4f}")
    with col_b:
        section("FF5 Factor Loadings")
        ff5_data = {"Factor":["Alpha","β Mkt-RF","β SMB","β HML","β RMW","β CMA"],
            "Coefficient":[res.get("FF5_Alpha",0),res.get("FF5_Beta_Mkt",0),
                           res.get("FF5_Beta_SMB",0),res.get("FF5_Beta_HML",0),
                           res.get("FF5_Beta_RMW",0),res.get("FF5_Beta_CMA",0)],
            "Significant":[res.get("FF5_Alpha_Sig","❌"),"—","—","—","—","—"]}
        st.dataframe(pd.DataFrame(ff5_data), use_container_width=True, hide_index=True)
        st.caption(f"FF5 Adj. R² = {res.get('FF5_AdjR2',0):.4f}")

    # Beta comparison
    fig_betas = go.Figure()
    fig_betas.add_trace(go.Bar(name="FF3",x=["β Mkt-RF","β SMB","β HML"],
        y=[res.get("FF3_Beta_Mkt",0),res.get("FF3_Beta_SMB",0),res.get("FF3_Beta_HML",0)],
        marker_color="#3182ce",opacity=0.8))
    fig_betas.add_trace(go.Bar(name="FF5",x=["β Mkt-RF","β SMB","β HML","β RMW (FF5)","β CMA (FF5)"],
        y=[res.get("FF5_Beta_Mkt",0),res.get("FF5_Beta_SMB",0),res.get("FF5_Beta_HML",0),
           res.get("FF5_Beta_RMW",0),res.get("FF5_Beta_CMA",0)],
        marker_color=color,opacity=0.8))
    fig_betas.add_hline(y=0,line_dash="dot",line_color="gray")
    fig_betas.update_layout(title=f"{COMPANIES[sel]} — Factor Beta Comparison (FF3 vs FF5)",
        barmode="group",height=320,plot_bgcolor="white",paper_bgcolor="white",
        yaxis=dict(gridcolor="#f5f5f5"),legend=dict(orientation="h"),margin=dict(t=50))
    st.plotly_chart(fig_betas, use_container_width=True)

    divider()
    # ── Forecasting ────────────────────────────────────────────────────────────
    section("🤖 Forecasting Models — Results")
    model_choice = st.selectbox("Select forecasting model:",
        ["ARIMA","LSTM Base","LSTM Tuned","Random Forest"], key="fc_model")
    model_map = {
        "ARIMA":         (st.session_state["arima"],      "#3182ce"),
        "LSTM Base":     (st.session_state["lstm_base"],  "#38a169"),
        "LSTM Tuned":    (st.session_state["lstm_tuned"], "#dd6b20"),
        "Random Forest": (st.session_state["rf"],         "#805ad5"),
    }
    data_dict, fc_color = model_map[model_choice]

    if data_dict and data_dict.get(sel):
        d = data_dict[sel]
        train_rmse = d.get("train_rmse")
        test_rmse  = d.get("test_rmse") or d.get("rmse")
        tr_display = f"${float(train_rmse):.2f}" if train_rmse is not None else "n/a"
        ts_display = f"${float(test_rmse):.2f}"  if test_rmse  is not None else "n/a"

        m1,m2,m3,m4 = st.columns(4)
        for col,label,val,delta in [
            (m1,"Train RMSE",tr_display,"In-sample fit"),
            (m2,"Test RMSE",ts_display,"Walk-forward validation"),
            (m3,"Forecast Horizon",str(d.get("forecast_days",126)),"Trading days (6 months)"),
            (m4,"Observations",str(d.get("n_obs","—")),f"{d.get('period_start','2015')} → {d.get('period_end','2026')}"),
        ]:
            with col:
                st.markdown(f"""<div class="metric-card">
                    <div class="label">{label}</div>
                    <div class="value" style="color:{fc_color};">{val}</div>
                    <div class="delta">{delta}</div>
                </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.plotly_chart(build_forecast_chart(sel, data_dict, model_choice, fc_color),
                        use_container_width=True)
    else:
        st.info(f"No {model_choice} data available. Please upload the complete ZIP file.")

    divider()
    # ── Generate Comparison ────────────────────────────────────────────────────
    section("📊 Generate Full Comparison — All 4 Stocks × All Models")
    MODEL_CONFIGS = [
        ("ARIMA","arima","#3182ce"),
        ("LSTM Base","lstm_base","#38a169"),
        ("LSTM Tuned","lstm_tuned","#dd6b20"),
        ("Random Forest","rf","#805ad5"),
    ]

    if st.button("🚀 Generate Comparison — All 4 Stocks × All Models", type="primary"):
        proc_banner("Generating comparison charts for NVDA, GOOGL, AMZN, AVGO "
                    "across ARIMA, LSTM Base, LSTM Tuned, and Random Forest.")

        for t in TICKERS:
            st.markdown(f"""<div style="font-family:'Syne',sans-serif;font-size:1.1rem;
                font-weight:700;color:{COLORS[t]};margin:1.5rem 0 0.3rem 0;
                border-left:4px solid {COLORS[t]};padding-left:0.8rem;">
                {COMPANIES[t]} ({t})</div>""", unsafe_allow_html=True)

            # Row 1: charts
            chart_cols = st.columns(4)
            for col,(mname,mkey,mcolor) in zip(chart_cols, MODEL_CONFIGS):
                mdata = st.session_state.get(mkey)
                with col:
                    st.markdown(f"""<div style="text-align:center;font-family:'Syne',sans-serif;
                        font-size:0.9rem;font-weight:700;color:{mcolor};margin-bottom:0.3rem;">
                        {mname}</div>""", unsafe_allow_html=True)
                    if mdata and mdata.get(t):
                        fig = build_forecast_chart(t, mdata, mname, mcolor, show_full=False)
                        fig.update_layout(height=270,margin=dict(t=8,b=30,l=45,r=10),
                            showlegend=True,
                            title=dict(text="", pad=dict(t=0)),
                            legend=dict(font=dict(size=8),orientation="h",yanchor="bottom",y=1.0,x=0),
                            xaxis=dict(gridcolor="#f5f5f5",tickfont=dict(size=8)),
                            yaxis=dict(tickprefix="$",gridcolor="#f5f5f5",tickfont=dict(size=8)))
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.markdown("""<div style="height:270px;display:flex;align-items:center;
                            justify-content:center;background:#f8fafc;border-radius:8px;
                            border:1px dashed #e2e8f0;font-size:0.8rem;color:#a0aec0;">
                            No data available</div>""", unsafe_allow_html=True)

            # Row 2: metrics cards
            metric_cols = st.columns(4)
            for col,(mname,mkey,mcolor) in zip(metric_cols, MODEL_CONFIGS):
                mdata = st.session_state.get(mkey)
                with col:
                    if mdata and mdata.get(t):
                        d = mdata[t]
                        train_r = d.get("train_rmse")
                        test_r  = float(d.get("test_rmse") or d.get("rmse") or 0)
                        tr_txt  = f"${float(train_r):.2f}" if train_r else "n/a"
                        st.markdown(f"""<div style="background:white;border-radius:8px;
                            border:1px solid #e2e8f0;padding:0.8rem;border-top:3px solid {mcolor};">
                            <div style="display:flex;justify-content:space-between;margin-bottom:0.4rem;">
                                <span style="font-size:0.75rem;color:#718096;">Train RMSE</span>
                                <span style="font-size:0.85rem;font-weight:700;color:{mcolor};">{tr_txt}</span>
                            </div>
                            <div style="display:flex;justify-content:space-between;margin-bottom:0.4rem;">
                                <span style="font-size:0.75rem;color:#718096;">Test RMSE</span>
                                <span style="font-size:0.85rem;font-weight:700;color:{mcolor};">${test_r:.2f}</span>
                            </div>
                            <div style="display:flex;justify-content:space-between;margin-bottom:0.4rem;">
                                <span style="font-size:0.75rem;color:#718096;">Folds</span>
                                <span style="font-size:0.85rem;font-weight:600;color:#4a5568;">{d.get("n_folds",11)}</span>
                            </div>
                            <div style="display:flex;justify-content:space-between;">
                                <span style="font-size:0.75rem;color:#718096;">Horizon</span>
                                <span style="font-size:0.85rem;font-weight:600;color:#4a5568;">{d.get("forecast_days",126)} days</span>
                            </div>
                            <div style="margin-top:0.5rem;text-align:center;font-size:0.7rem;
                                color:#a0aec0;border-top:1px solid #f0f0f0;padding-top:0.4rem;">
                                Walk-forward · 126-day horizon</div>
                        </div>""", unsafe_allow_html=True)
                    else:
                        st.markdown("""<div style="background:#f8fafc;border-radius:8px;
                            border:1px dashed #e2e8f0;padding:0.8rem;
                            text-align:center;color:#a0aec0;font-size:0.8rem;">No data</div>""",
                            unsafe_allow_html=True)

            divider()

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — SENTIMENT ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🧠  Sentiment Analysis":
    st.markdown('<div class="page-header">Sentiment Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">FinBERT-powered sentiment analysis across SEC filings, Yahoo Finance news, and equity research reports</div>', unsafe_allow_html=True)

    if not st.session_state["data_loaded"]:
        st.info("📁 Please upload the data ZIP file using the sidebar.")
        st.stop()

    proc_banner("Text preprocessing: HTML tag removal, boilerplate legal phrase filtering, "
                "number/percentage stripping, sentence segmentation, minimum 5-word filter, "
                "FinBERT tokenization with 400-token chunks and 50-token overlap.")

    # ── Data sources banner ────────────────────────────────────────────────────
    st.markdown("""
    <div style="background:white;border-radius:12px;padding:1.2rem;border:1px solid #e2e8f0;margin-bottom:1rem;">
        <div style="font-family:'Syne',sans-serif;font-weight:700;font-size:1rem;color:#1a202c;margin-bottom:0.7rem;">
            📡 Three Sentiment Data Sources
        </div>
        <span class="source-badge badge-sec">🏛️ SEC EDGAR — 10-K & 10-Q MD&A (2015–2026, filtered 2025–2026 for final)</span>
        <span class="source-badge badge-yahoo">📰 Yahoo Finance — News Headlines & Summaries (RSS + yfinance API)</span>
        <span class="source-badge badge-equity">📑 Equity Research — Morningstar · DBS Group Research · Bank of America · CMB International</span>
    </div>
    """, unsafe_allow_html=True)

    sel_sent = st.selectbox("Select stock for sentiment analysis:", TICKERS,
                             format_func=lambda t:f"{COMPANIES[t]} ({t})", key="sent_ticker")
    color = COLORS[sel_sent]

    # Parse final sentiment
    sf = st.session_state.get("sent_final", {})
    fd = {}
    if sf and sel_sent in sf and sf[sel_sent] is not None:
        fd = parse_final_sentiment(sf[sel_sent])

    divider()

    # ── Overall Summary ────────────────────────────────────────────────────────
    section(f"📊 {COMPANIES[sel_sent]} ({sel_sent}) — Overall Sentiment Summary")

    if fd:
        overall  = fd.get("overall","—")
        compound = fd.get("compound","—")
        strength = fd.get("strength","—")
        pct_pos  = fd.get("pct_pos","—")
        pct_neg  = fd.get("pct_neg","—")
        pct_neu  = fd.get("pct_neu","—")
        total    = fd.get("total","—")

        sent_class = ("sent-positive" if "POSITIVE" in str(overall).upper()
                      else "sent-negative" if "NEGATIVE" in str(overall).upper()
                      else "sent-neutral")

        m1,m2,m3,m4,m5 = st.columns(5)
        for col,label,val,dlt in [
            (m1,"Overall Sentiment",f'<span class="{sent_class}">{overall}</span>',"All sources combined"),
            (m2,"Avg Compound Score",f'<span style="color:{color};font-size:1.4rem;font-weight:700;">{compound}</span>',"-1 (neg) to +1 (pos)"),
            (m3,"Sentiment Strength",f'<span style="color:{color};font-size:1.4rem;font-weight:700;">{strength}</span>',"Score out of 100"),
            (m4,"% Positive Signals",f'<span style="color:#38a169;font-size:1.4rem;font-weight:700;">{pct_pos}</span>',"Bullish sentences"),
            (m5,"Total Items Scored",f'<span style="color:{color};font-size:1.4rem;font-weight:700;">{total}</span>',"Across all 3 sources"),
        ]:
            with col:
                st.markdown(f"""<div class="metric-card">
                    <div class="label">{label}</div>
                    <div class="value">{val}</div>
                    <div class="delta">{dlt}</div>
                </div>""", unsafe_allow_html=True)

        # Sentiment donut
        ppos = safe_float(pct_pos); pneg = safe_float(pct_neg); pneu = safe_float(pct_neu)
        if ppos + pneg + pneu > 0:
            col_d, col_r = st.columns([1,2])
            with col_d:
                fig_donut = go.Figure(go.Pie(
                    values=[ppos,pneg,pneu], labels=["Positive","Negative","Neutral"],
                    hole=0.6, marker_colors=["#48bb78","#fc8181","#a0aec0"],
                    textfont_size=12))
                fig_donut.update_layout(height=280,showlegend=True,
                    legend=dict(orientation="h",yanchor="bottom",y=-0.15),
                    annotations=[dict(text=f"<b>{overall}</b>",x=0.5,y=0.5,
                        font=dict(size=13,color=color),showarrow=False)],
                    margin=dict(t=20,b=20),paper_bgcolor="white")
                st.plotly_chart(fig_donut, use_container_width=True)

            with col_r:
                # Compound score half-circle gauge (-1 to +1)
                cmp_raw = fd.get("compound", "0")
                cmp_val = safe_float(str(cmp_raw).replace("+",""))
                str_val = safe_float_strength(strength)
                gauge_color = ("#38a169" if cmp_val > 0.05
                               else "#e53e3e" if cmp_val < -0.05
                               else "#dd6b20")
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number+delta",
                    value=round(cmp_val, 4),
                    number=dict(
                        font=dict(size=36, color=gauge_color, family="Syne"),
                        prefix="",
                        valueformat="+.4f",
                    ),
                    delta=dict(
                        reference=0,
                        increasing=dict(color="#38a169"),
                        decreasing=dict(color="#e53e3e"),
                        font=dict(size=13),
                    ),
                    title=dict(
                        text=f"Avg Compound Score<br><span style='font-size:11px;color:#718096'>"
                             f"Strength: {str_val:.1f}/100 &nbsp;|&nbsp; "
                             f"Label: {overall}</span>",
                        font=dict(size=14, color="#1a202c"),
                    ),
                    gauge=dict(
                        axis=dict(
                            range=[-1, 1],
                            tickvals=[-1, -0.5, 0, 0.5, 1],
                            ticktext=["-1<br>Max Neg", "-0.5", "0<br>Neutral", "+0.5", "+1<br>Max Pos"],
                            tickfont=dict(size=10),
                        ),
                        bar=dict(color=gauge_color, thickness=0.28),
                        bgcolor="white",
                        borderwidth=1,
                        bordercolor="#e2e8f0",
                        steps=[
                            dict(range=[-1,   -0.05], color="#fee2e2"),
                            dict(range=[-0.05, 0.05], color="#fef3c7"),
                            dict(range=[0.05,  1.0],  color="#d1fae5"),
                        ],
                        threshold=dict(
                            line=dict(color="#2d3748", width=3),
                            thickness=0.80,
                            value=cmp_val,
                        ),
                    ),
                ))
                fig_gauge.update_layout(
                    height=300,
                    margin=dict(t=80, b=10, l=30, r=30),
                    paper_bgcolor="white",
                    font=dict(family="DM Sans"),
                )
                st.plotly_chart(fig_gauge, use_container_width=True)
    else:
        st.warning("⚠️ Final sentiment summary not found. Check ZIP contains Final_Sentiment_Results files.")

    divider()

    # ── Source Breakdown ───────────────────────────────────────────────────────
    section("📂 Breakdown by Data Source")

    sources = [
        ("🏛️ SEC EDGAR (MD&A)","badge-sec","#3182ce",
         "Annual 10-K and quarterly 10-Q MD&A sections (2015–2026). Final aggregate uses 2025 & 2026 filings only.",
         fd.get("sec_n","—"),fd.get("sec_comp","—"),fd.get("sec_pos","—"),fd.get("sec_neg","—"),fd.get("sec_neu","—"),fd.get("sec_sent","—"),fd.get("sec_str","—")),
        ("📰 Yahoo Finance News","badge-yahoo","#38a169",
         "RSS feed + yfinance API news headlines and summaries. Scored on title + summary combined.",
         fd.get("yahoo_n","—"),fd.get("yahoo_comp","—"),fd.get("yahoo_pos","—"),fd.get("yahoo_neg","—"),fd.get("yahoo_neu","—"),fd.get("yahoo_sent","—"),fd.get("yahoo_str","—")),
        ("📑 Equity Research Reports","badge-equity","#805ad5",
         "PDF reports from Morningstar, DBS Group Research, Bank of America, CMB International. Institution-level aggregation.",
         fd.get("eq_n","—"),fd.get("eq_comp","—"),fd.get("eq_pos","—"),fd.get("eq_neg","—"),fd.get("eq_neu","—"),fd.get("eq_sent","—"),fd.get("eq_str","—")),
    ]

    for src_name,badge_class,src_color,desc,n,comp,pos,neg,neu,sent,strn in sources:
        sc = ("sent-positive" if "POSITIVE" in str(sent).upper()
              else "sent-negative" if "NEGATIVE" in str(sent).upper()
              else "sent-neutral")
        st.markdown(f"""
        <div style="background:white;border-radius:12px;padding:1.2rem;border:1px solid #e2e8f0;
            border-left:4px solid {src_color};margin-bottom:0.8rem;">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.5rem;">
                <div style="flex:1;min-width:200px;">
                    <span class="source-badge {badge_class}">{src_name}</span>
                    <div style="font-size:0.82rem;color:#718096;margin-top:0.4rem;">{desc}</div>
                </div>
                <div style="display:flex;gap:1.5rem;flex-wrap:wrap;align-items:center;">
                    <div style="text-align:center;"><div style="font-size:0.7rem;color:#718096;text-transform:uppercase;">Avg Score</div><div style="font-weight:700;color:{src_color};font-size:1rem;">{comp}</div></div>
                    <div style="text-align:center;"><div style="font-size:0.7rem;color:#718096;text-transform:uppercase;">% Positive</div><div style="font-weight:700;color:#38a169;font-size:1rem;">{pos}</div></div>
                    <div style="text-align:center;"><div style="font-size:0.7rem;color:#718096;text-transform:uppercase;">% Negative</div><div style="font-weight:700;color:#e53e3e;font-size:1rem;">{neg}</div></div>
                    <div style="text-align:center;"><div style="font-size:0.7rem;color:#718096;text-transform:uppercase;">% Neutral</div><div style="font-weight:700;color:#718096;font-size:1rem;">{neu}</div></div>
                    <div style="text-align:center;"><div style="font-size:0.7rem;color:#718096;text-transform:uppercase;">Strength</div><div style="font-weight:700;color:{src_color};font-size:1rem;">{strn}</div></div>
                    <div style="text-align:center;"><div style="font-size:0.7rem;color:#718096;text-transform:uppercase;">Verdict</div><div class="{sc}" style="font-size:1rem;">{sent}</div></div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

    divider()

    # ── SEC Sentiment over time ────────────────────────────────────────────────
    sec_data = st.session_state.get("sent_sec", {})
    if sec_data and sel_sent in sec_data and sec_data[sel_sent] is not None:
        section("📅 SEC Filing Sentiment Over Time (2015–2026)")
        proc_banner("SEC filings filtered to 10-K and 10-Q types. FinBERT chunked scoring applied. "
                    "Compound score aggregated per filing date.")
        sec_df = sec_data[sel_sent].copy()
        if "Filing Date" in sec_df.columns and "Compound Score" in sec_df.columns:
            sec_df["Filing Date"] = pd.to_datetime(sec_df["Filing Date"])
            sec_df = sec_df.sort_values("Filing Date")
            fig_sec = go.Figure()
            fig_sec.add_trace(go.Bar(
                x=sec_df["Filing Date"], y=sec_df["Compound Score"],
                marker_color=[("#48bb78" if v>=0 else "#fc8181") for v in sec_df["Compound Score"]],
                name="Compound Score",
                customdata=sec_df.get("Filing Type",""),
                hovertemplate="<b>%{customdata}</b><br>Date: %{x}<br>Score: %{y:.4f}<extra></extra>"))
            fig_sec.add_hline(y=0,line_dash="dot",line_color="gray")
            # Add 2025/2026 highlight
            fig_sec.add_vrect(x0="2025-01-01",x1="2027-01-01",
                              fillcolor="#3182ce",opacity=0.05,line_width=0,
                              annotation_text="Used in Final",annotation_position="top left")
            fig_sec.update_layout(title=f"{COMPANIES[sel_sent]} — SEC Filing Sentiment Trend",
                height=350,yaxis_title="Compound Sentiment Score",xaxis_title="Filing Date",
                plot_bgcolor="white",paper_bgcolor="white",yaxis=dict(gridcolor="#f5f5f5"))
            st.plotly_chart(fig_sec, use_container_width=True)

    # ── Equity Research Sentiment ──────────────────────────────────────────────
    eq_data = st.session_state.get("sent_equity", {})
    if eq_data and sel_sent in eq_data and eq_data[sel_sent] is not None:
        section("📑 Equity Research Reports — Sentence-Level Sentiment")
        proc_banner("PDF reports processed sentence by sentence. Each sentence scored with FinBERT. "
                    "Aggregated by institution and by report file.")
        eq_df = eq_data[sel_sent].copy()

        if "Institution" in eq_df.columns and "Compound Score" in eq_df.columns:
            # By institution
            by_inst = eq_df.groupby("Institution").agg(
                Avg_Compound=("Compound Score","mean"),
                N_Sentences=("Compound Score","count"),
                Pct_Positive=("Sentiment Label", lambda x: (x=="positive").sum()/len(x)*100),
                Pct_Negative=("Sentiment Label", lambda x: (x=="negative").sum()/len(x)*100),
                Pct_Neutral=("Sentiment Label",  lambda x: (x=="neutral").sum()/len(x)*100),
            ).round(4).reset_index().sort_values("Avg_Compound",ascending=False)

            col_inst, col_dist = st.columns(2)
            with col_inst:
                st.markdown("**By Institution — Average Compound Score**")
                inst_colors = [("#38a169" if v>0.05 else "#fc8181" if v<-0.05 else "#ed8936")
                               for v in by_inst["Avg_Compound"]]
                fig_inst = go.Figure(go.Bar(
                    y=by_inst["Institution"], x=by_inst["Avg_Compound"],
                    orientation="h", marker_color=inst_colors,
                    text=[f"{v:+.4f}" for v in by_inst["Avg_Compound"]],
                    textposition="outside",
                    customdata=by_inst["N_Sentences"],
                    hovertemplate="<b>%{y}</b><br>Score: %{x:.4f}<br>Sentences: %{customdata}<extra></extra>"))
                fig_inst.add_vline(x=0,line_dash="dot",line_color="gray")
                fig_inst.update_layout(height=280,xaxis_title="Avg Compound Score",
                    plot_bgcolor="white",paper_bgcolor="white",
                    xaxis=dict(gridcolor="#f5f5f5"),margin=dict(t=20,b=20))
                st.plotly_chart(fig_inst, use_container_width=True)

            with col_dist:
                st.markdown("**Sentiment Distribution by Institution**")
                fig_stack = go.Figure()
                for inst_name in by_inst["Institution"]:
                    row = by_inst[by_inst["Institution"]==inst_name].iloc[0]
                    fig_stack.add_trace(go.Bar(
                        name=inst_name,
                        x=["Positive","Neutral","Negative"],
                        y=[row["Pct_Positive"],row["Pct_Neutral"],row["Pct_Negative"]],
                        text=[f"{row['Pct_Positive']:.0f}%",f"{row['Pct_Neutral']:.0f}%",f"{row['Pct_Negative']:.0f}%"],
                        textposition="auto"))
                fig_stack.update_layout(height=280,barmode="group",
                    plot_bgcolor="white",paper_bgcolor="white",
                    yaxis=dict(title="%",gridcolor="#f5f5f5"),
                    legend=dict(orientation="h"),margin=dict(t=20,b=20))
                st.plotly_chart(fig_stack, use_container_width=True)

            # Sentence distribution chart
            sent_counts = eq_df["Sentiment Label"].value_counts()
            fig_pie = go.Figure(go.Pie(
                labels=sent_counts.index, values=sent_counts.values,
                marker_colors=["#48bb78","#a0aec0","#fc8181"],
                hole=0.5, textfont_size=11))
            fig_pie.update_layout(
                title=f"{COMPANIES[sel_sent]} — Equity Research: Sentence Label Distribution ({len(eq_df):,} sentences)",
                height=280,paper_bgcolor="white",
                legend=dict(orientation="h"),margin=dict(t=50,b=10))
            st.plotly_chart(fig_pie, use_container_width=True)

    # ── Yahoo News ─────────────────────────────────────────────────────────────
    yahoo_data = st.session_state.get("sent_yahoo", {})
    if yahoo_data and sel_sent in yahoo_data and yahoo_data[sel_sent] is not None:
        section("📰 Yahoo Finance News — Sentiment Scores")
        yahoo_df = yahoo_data[sel_sent].copy()
        if "Compound Score" in yahoo_df.columns:
            fig_yahoo = go.Figure(go.Bar(
                x=list(range(len(yahoo_df))), y=yahoo_df["Compound Score"],
                marker_color=[("#48bb78" if v>=0 else "#fc8181") for v in yahoo_df["Compound Score"]],
                hovertemplate="Score: %{y:.4f}<extra></extra>"))
            fig_yahoo.add_hline(y=0,line_dash="dot",line_color="gray")
            fig_yahoo.update_layout(title=f"{COMPANIES[sel_sent]} — Yahoo Finance News Sentiment",
                height=300,yaxis_title="Compound Score",xaxis_title="News Articles",
                xaxis=dict(showticklabels=False),
                plot_bgcolor="white",paper_bgcolor="white",yaxis=dict(gridcolor="#f5f5f5"))
            st.plotly_chart(fig_yahoo, use_container_width=True)

            col_p, col_n = st.columns(2)
            with col_p:
                st.markdown("**🟢 Most Positive Headlines**")
                if "Title" in yahoo_df.columns:
                    for _,row in yahoo_df.nlargest(3,"Compound Score")[["Title","Compound Score"]].iterrows():
                        st.markdown(f"- {str(row['Title'])[:90]}... `{row['Compound Score']:.3f}`")
            with col_n:
                st.markdown("**🔴 Most Negative Headlines**")
                if "Title" in yahoo_df.columns:
                    for _,row in yahoo_df.nsmallest(3,"Compound Score")[["Title","Compound Score"]].iterrows():
                        st.markdown(f"- {str(row['Title'])[:90]}... `{row['Compound Score']:.3f}`")

    divider()

    # ══════════════════════════════════════════════════════════════════════════
    # CROSS-STOCK COMPARISON
    # ══════════════════════════════════════════════════════════════════════════
    section("📊 Cross-Stock Sentiment Comparison — Generate Report")

    if st.button("🚀 Generate Cross-Stock Sentiment Comparison", type="primary"):
        proc_banner("Aggregating FinBERT sentiment across all 4 stocks and 3 data sources "
                    "for cross-stock comparison. Final aggregate uses N-weighted compound scores.")

        # Build aggregated data from Final Sentiment files
        agg_data = {}
        for t in TICKERS:
            fd_t = {}
            if sf and t in sf and sf[t] is not None:
                fd_t = parse_final_sentiment(sf[t])

            agg_data[t] = {
                "overall":   safe_float(fd_t.get("compound","0")),
                "strength":  safe_float_strength(fd_t.get("strength","50")),
                "pct_pos":   safe_float(fd_t.get("pct_pos","0")),
                "pct_neg":   safe_float(fd_t.get("pct_neg","0")),
                "pct_neu":   safe_float(fd_t.get("pct_neu","0")),
                "total":     int(safe_float(fd_t.get("total","0"))),
                "sent_label":fd_t.get("overall","POSITIVE"),
                "sec_comp":  safe_float(fd_t.get("sec_comp","0")),
                "yahoo_comp":safe_float(fd_t.get("yahoo_comp","0")),
                "eq_comp":   safe_float(fd_t.get("eq_comp","0")),
            }

        # ── Panel 1: Overall compound bar ─────────────────────────────────────
        st.markdown("### 📊 Overall Compound Score (All Sources Combined)")
        comps = [agg_data[t]["overall"] for t in TICKERS]
        bar_cls = ["#27AE60" if c>0.05 else "#C0392B" if c<-0.05 else "#E67E22" for c in comps]
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            x=TICKERS, y=comps,
            marker_color=bar_cls,
            text=[f"{c:+.4f}<br>{agg_data[t]['sent_label']}" for t,c in zip(TICKERS,comps)],
            textposition="outside",
            customdata=[COMPANIES[t] for t in TICKERS],
            hovertemplate="<b>%{customdata} (%{x})</b><br>Compound: %{y:+.4f}<extra></extra>",
            width=0.5))
        fig1.add_hline(y=0,line_dash="dash",line_color="#2C3E50",line_width=1.5,opacity=0.5)
        lim = max(abs(c) for c in comps)+0.15 if comps else 0.5
        fig1.update_layout(height=380,yaxis=dict(range=[-lim,lim],title="Avg Compound Score",gridcolor="#f5f5f5"),
            xaxis=dict(ticktext=[f"{t}<br>{COMPANIES[t]}" for t in TICKERS],tickvals=TICKERS),
            plot_bgcolor="#fafafa",paper_bgcolor="white",margin=dict(t=40,b=20))
        # Color x tick labels
        fig1.update_xaxes(tickfont=dict(size=11))
        st.plotly_chart(fig1, use_container_width=True)

        st.markdown("---")

        # ── Panel 2+3 side by side: By section + Strength ─────────────────────
        col2, col3 = st.columns(2)

        with col2:
            st.markdown("### 📊 Compound by Section")
            st.caption("SEC EDGAR [2025 & 2026] · Yahoo Finance News [all] · Equity Research [all]")
            sec_cls = "#2C3E50"; yah_cls = "#2980B9"; eq_cls = "#8E44AD"
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(name="SEC EDGAR",x=TICKERS,
                y=[agg_data[t]["sec_comp"] for t in TICKERS],
                marker_color=sec_cls,opacity=0.88,
                text=[f"{agg_data[t]['sec_comp']:+.3f}" for t in TICKERS],textposition="outside"))
            fig2.add_trace(go.Bar(name="Yahoo Finance",x=TICKERS,
                y=[agg_data[t]["yahoo_comp"] for t in TICKERS],
                marker_color=yah_cls,opacity=0.88,
                text=[f"{agg_data[t]['yahoo_comp']:+.3f}" for t in TICKERS],textposition="outside"))
            fig2.add_trace(go.Bar(name="Equity Research",x=TICKERS,
                y=[agg_data[t]["eq_comp"] for t in TICKERS],
                marker_color=eq_cls,opacity=0.88,
                text=[f"{agg_data[t]['eq_comp']:+.3f}" for t in TICKERS],textposition="outside"))
            fig2.add_hline(y=0,line_dash="dash",line_color="#2C3E50",line_width=1.2,opacity=0.4)
            fig2.update_layout(barmode="group",height=400,
                yaxis=dict(title="Avg Compound Score",gridcolor="#f5f5f5"),
                plot_bgcolor="#fafafa",paper_bgcolor="white",
                legend=dict(orientation="h",yanchor="bottom",y=1.02),
                margin=dict(t=20,b=20))
            st.plotly_chart(fig2, use_container_width=True)

        with col3:
            st.markdown("### 📊 Sentiment Strength Index")
            st.caption("0 = Max Negative · 50 = Neutral · 100 = Max Positive")
            strengths = [agg_data[t]["strength"] for t in TICKERS]
            str_colors = ["#27AE60" if s>60 else "#C0392B" if s<40 else "#E67E22" for s in strengths]
            fig3 = go.Figure(go.Bar(
                y=[f"{t}  ({COMPANIES[t]})" for t in TICKERS],
                x=strengths, orientation="h",
                marker_color=str_colors, opacity=0.88,
                text=[f"{s:.1f}" for s in strengths], textposition="outside",
                width=0.5))
            fig3.add_vline(x=50,line_dash="dash",line_color="#7F8C8D",line_width=2,opacity=0.7,
                           annotation_text="Neutral (50)",annotation_position="top right",
                           annotation_font_size=11)
            fig3.add_vline(x=60,line_dash="dot",line_color="#27AE60",line_width=1.5,opacity=0.6,
                           annotation_text="Positive (60)",annotation_position="bottom right",
                           annotation_font_size=10)
            fig3.add_vline(x=40,line_dash="dot",line_color="#C0392B",line_width=1.5,opacity=0.6,
                           annotation_text="Negative (40)",annotation_position="bottom left",
                           annotation_font_size=10)
            fig3.add_vrect(x0=0,x1=40,fillcolor="#E74C3C",opacity=0.04,line_width=0)
            fig3.add_vrect(x0=40,x1=60,fillcolor="#F39C12",opacity=0.04,line_width=0)
            fig3.add_vrect(x0=60,x1=105,fillcolor="#2ECC71",opacity=0.04,line_width=0)
            fig3.update_layout(height=400,xaxis=dict(range=[0,105],title="Sentiment Strength (0–100)",gridcolor="#f5f5f5"),
                plot_bgcolor="#fafafa",paper_bgcolor="white",
                yaxis=dict(tickfont=dict(size=11)),margin=dict(t=20,b=20))
            # Color y labels by stock
            fig3.update_yaxes(tickfont=dict(size=11))
            st.plotly_chart(fig3, use_container_width=True)

        st.markdown("---")

        # ── Panel 4+5: Distribution stacked + Scatter ─────────────────────────
        col4, col5 = st.columns(2)

        with col4:
            st.markdown("### 📊 Sentiment Distribution (All Sources Combined)")
            fig4 = go.Figure()
            pos_vals = [agg_data[t]["pct_pos"] for t in TICKERS]
            neu_vals = [agg_data[t]["pct_neu"] for t in TICKERS]
            neg_vals = [agg_data[t]["pct_neg"] for t in TICKERS]
            fig4.add_trace(go.Bar(name="Positive",x=TICKERS,y=pos_vals,
                marker_color="#2ECC71",opacity=0.88,
                text=[f"{v:.1f}%" for v in pos_vals],textposition="inside",textfont_color="white"))
            fig4.add_trace(go.Bar(name="Neutral",x=TICKERS,y=neu_vals,
                marker_color="#F39C12",opacity=0.88,
                text=[f"{v:.1f}%" for v in neu_vals],textposition="inside",textfont_color="white"))
            fig4.add_trace(go.Bar(name="Negative",x=TICKERS,y=neg_vals,
                marker_color="#E74C3C",opacity=0.88,
                text=[f"{v:.1f}%" for v in neg_vals],textposition="inside",textfont_color="white"))
            fig4.update_layout(barmode="stack",height=380,
                yaxis=dict(title="Distribution (%)",range=[0,100],gridcolor="#f5f5f5"),
                plot_bgcolor="#fafafa",paper_bgcolor="white",
                legend=dict(orientation="h",yanchor="bottom",y=1.02),margin=dict(t=20,b=20))
            st.plotly_chart(fig4, use_container_width=True)

        with col5:
            st.markdown("### 📊 Strength vs Data Volume")
            st.caption("Each dot = one stock")
            fig5 = go.Figure()
            for t in TICKERS:
                fig5.add_trace(go.Scatter(
                    x=[agg_data[t]["total"]], y=[round(agg_data[t]["strength"]/100, 3)],
                    mode="markers+text",name=t,
                    marker=dict(size=30,color=COLORS[t],opacity=0.88,
                                line=dict(width=2.5,color="white")),
                    text=[f"{t}<br>{agg_data[t]['overall']:+.4f}"],
                    textposition="top right",
                    textfont=dict(size=10,color=COLORS[t])))
            fig5.add_hline(y=0.5,line_dash="dash",line_color="#7F8C8D",line_width=1.5,opacity=0.6)
            fig5.add_hrect(y0=0.6,y1=1.02,fillcolor="#2ECC71",opacity=0.05,line_width=0)
            fig5.add_hrect(y0=0,y1=0.4,fillcolor="#E74C3C",opacity=0.05,line_width=0)
            fig5.update_layout(height=380,showlegend=False,
                xaxis=dict(title="Total Items Scored (All Sources)",gridcolor="#f5f5f5"),
                yaxis=dict(title="Sentiment Strength (0–1)",range=[0,1],gridcolor="#f5f5f5"),
                plot_bgcolor="#fafafa",paper_bgcolor="white",margin=dict(t=20,b=20))
            st.plotly_chart(fig5, use_container_width=True)

        st.markdown("---")

        # ── Panel 6: Leaderboard ──────────────────────────────────────────────
        st.markdown("### 🏆 Sentiment Leaderboard")
        sorted_t = sorted(TICKERS, key=lambda t: agg_data[t]["overall"], reverse=True)
        medals = ["🥇","🥈","🥉","4️⃣"]

        lb_cols = st.columns(4)
        for rank,(t,col) in enumerate(zip(sorted_t, lb_cols)):
            ad = agg_data[t]
            sent_c = ("#27AE60" if "POSITIVE" in str(ad["sent_label"]).upper()
                      else "#C0392B" if "NEGATIVE" in str(ad["sent_label"]).upper()
                      else "#E67E22")
            with col:
                st.markdown(f"""
                <div style="background:#1A1A2E;border-radius:12px;padding:1.2rem;
                    border:2px solid {COLORS[t]};min-height:240px;">
                    <div style="font-size:1.3rem;margin-bottom:0.3rem;">{medals[rank]}</div>
                    <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:700;
                        color:{COLORS[t]};margin-bottom:0.6rem;">
                        #{rank+1} {t} — {COMPANIES[t]}</div>
                    <div style="font-size:0.85rem;font-weight:700;color:{sent_c};margin-bottom:0.4rem;">
                        {ad['sent_label']}</div>
                    <div style="font-size:0.82rem;color:#BDC3C7;line-height:1.7;">
                        Compound: <strong style="color:{COLORS[t]};">{ad['overall']:+.4f}</strong><br>
                        Strength: <strong style="color:{COLORS[t]};">{ad['strength']:.1f}/100</strong><br>
                        +{ad['pct_pos']:.1f}% pos · -{ad['pct_neg']:.1f}% neg<br>
                        N = {ad['total']:,} items
                    </div>
                    <div style="margin-top:0.6rem;font-size:0.72rem;color:#718096;line-height:1.5;">
                        SEC: {agg_data[t]['sec_comp']:+.4f}<br>
                        Yahoo: {agg_data[t]['yahoo_comp']:+.4f}<br>
                        Equity: {agg_data[t]['eq_comp']:+.4f}
                    </div>
                </div>""", unsafe_allow_html=True)

        insight_box("All 4 selected stocks show predominantly positive sentiment across equity research reports "
                    "— consistent with their strong factor and forecasting signals, validating the integrated framework hypothesis.")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — DATA DOWNLOAD
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💾  Data Download":
    st.markdown('<div class="page-header">Data Download</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Cleaned and processed stock data — ready for download</div>', unsafe_allow_html=True)

    proc_banner("Full data cleaning pipeline: (1) missing value imputation via forward-fill, "
                "(2) zero-price rows removed, (3) daily returns = log(Pt/Pt-1), "
                "(4) excess returns = stock return minus risk-free rate, "
                "(5) Fama-French factors merged by date, (6) all 15 sheets standardized to common trading calendar 2015–2026.")

    divider()
    section("📋 Dataset Overview")

    st.markdown("""
    <div style="background:white;border-radius:12px;padding:1.4rem;border:1px solid #e2e8f0;margin-bottom:1rem;">
        <div style="font-family:'Syne',sans-serif;font-weight:700;font-size:1.05rem;color:#1a202c;margin-bottom:1rem;">What the Dataset Contains</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem;font-size:0.88rem;color:#4a5568;">
            <div><strong style="color:#2d3748;">Coverage</strong><br>15 large-cap U.S. tech stocks<br>2,826 trading days per stock<br>January 2, 2015 → March 30, 2026</div>
            <div><strong style="color:#2d3748;">Data per Sheet</strong><br>Daily adjusted closing price<br>S&P 500 daily reference<br>3-Month T-Bill risk-free rate</div>
            <div style="margin-top:0.8rem;"><strong style="color:#2d3748;">Computed Returns</strong><br>Daily return (stock)<br>Daily return (S&P 500)<br>Excess return (stock − Rf)<br>Excess return (FF-adjusted)</div>
            <div style="margin-top:0.8rem;"><strong style="color:#2d3748;">Fama-French Factors</strong><br><em>3-Factor:</em> Mkt-RF, SMB, HML, RF<br><em>5-Factor:</em> Mkt-RF, SMB, HML, RMW, CMA, RF<br>All at daily frequency</div>
        </div>
    </div>""", unsafe_allow_html=True)

    section("🏢 The 15-Stock Universe")
    universe_df = pd.DataFrame({
        "Ticker":   list(ALL_SHEETS.values()),
        "Company":  list(ALL_SHEETS.keys()),
        "Status":   ["⭐ Selected for Analysis" if t in TICKERS else "Universe Stock" for t in ALL_SHEETS.values()],
    })
    st.dataframe(universe_df.style.apply(
        lambda row: ["background-color:#fffde7;font-weight:600;" if "Selected" in row["Status"] else "" for _ in row],
        axis=1), use_container_width=True, hide_index=True, height=460)

    divider()
    section("👁️ Sample Data Preview")
    if st.session_state["data_loaded"] and st.session_state["stocks_df"]:
        preview_ticker = st.selectbox("Preview sheet:",list(ALL_SHEETS.values()),
            format_func=lambda t:f"{[k for k,v in ALL_SHEETS.items() if v==t][0]} ({t})",
            key="preview_ticker")
        df_preview = st.session_state["stocks_df"].get(preview_ticker)
        if df_preview is not None:
            st.dataframe(df_preview.head(10).style.format(
                {c:"{:.6f}" for c in df_preview.select_dtypes(include=[float]).columns}),
                use_container_width=True, height=280)
            st.caption(f"Showing first 10 rows of {preview_ticker} | "
                       f"Total: {len(df_preview):,} rows × {len(df_preview.columns)} columns")
            with st.expander("📖 Column Glossary"):
                st.markdown("""
| Column | Description |
|--------|-------------|
| `{TICKER}` | Daily closing price (USD, adjusted) |
| `S&P500` | S&P 500 index level |
| `T bill (US03M)` | 3-Month T-Bill annualized yield |
| `Daily return {TICKER}` | Log daily return of the stock |
| `Daily return S&P500` | Log daily return of S&P 500 |
| `Excess Return {TICKER}` | Stock return minus daily T-Bill rate |
| `Excess Return S&P500` | S&P 500 excess return (CAPM market factor) |
| `Excess Return {TICKER} FF` | Excess return aligned with FF factor dates |
| `Mkt-RF` | FF3 market risk premium factor |
| `SMB` | FF3 small-minus-big size factor |
| `HML` | FF3 high-minus-low value factor |
| `RF` | FF3 daily risk-free rate |
| `Mkt-RF (5ff)` | FF5 market risk premium |
| `SMB (5ff)` | FF5 size factor |
| `HML (5ff)` | FF5 value factor |
| `RMW (5ff)` | FF5 profitability factor (robust minus weak) |
| `CMA (5ff)` | FF5 investment factor (conservative minus aggressive) |
""")

    divider()
    section("⬇️ Download Data")
    if st.session_state.get("stocks_excel_bytes"):
        st.download_button(label="📥 Download Full Stocks Dataset (stocks_data.xlsx)",
            data=st.session_state["stocks_excel_bytes"],
            file_name="stocks_data_cleaned.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary")
        st.caption("Contains all 15 sheets with cleaned prices, returns, and Fama-French factors.")
    else:
        st.info("📁 Upload the data ZIP file to enable download.")

    if st.session_state["data_loaded"] and st.session_state["stocks_df"]:
        st.markdown("<br>", unsafe_allow_html=True)
        metric_row([
            ("Total Stocks","15","Large-cap U.S. tech"),
            ("Trading Days","2,826","Per stock"),
            ("Date Range","11 Years","2015 – 2026"),
            ("Total Data Points",f"{15*2826*27:,}","Across all cells"),
            ("FF Factors","9","3-factor + 5-factor sets"),
            ("Selected Stocks","4","NVDA · GOOGL · AMZN · AVGO"),
        ])

    divider()

    # ── Stock Price Visual Generator ──────────────────────────────────────────
    section("📊 Stock Price History Viewer")
    st.markdown("""
    <div style="font-size:0.88rem;color:#718096;margin-bottom:1rem;
                font-family:'DM Sans',sans-serif;">
    Select any of the 15 stocks to generate its full historical price chart
    from January 2015 to March 2026.
    </div>""", unsafe_allow_html=True)

    if st.session_state["data_loaded"] and st.session_state["stocks_df"]:
        col_sel, col_btn = st.columns([3, 1])
        with col_sel:
            vis_ticker = st.selectbox(
                "Choose a stock:",
                list(ALL_SHEETS.values()),
                format_func=lambda t: f"{[k for k,v in ALL_SHEETS.items() if v==t][0]} ({t})",
                key="vis_price_ticker"
            )
        with col_btn:
            st.markdown("<br>", unsafe_allow_html=True)
            gen_price = st.button("📈 Generate Chart", key="gen_price_btn", type="primary")

        if gen_price:
            df_vis = st.session_state["stocks_df"].get(vis_ticker)
            if df_vis is not None and vis_ticker in df_vis.columns:
                price_s = df_vis[vis_ticker].dropna()
                sheet_name = [k for k,v in ALL_SHEETS.items() if v==vis_ticker][0]

                # Compute stats
                total_ret = ((price_s.iloc[-1] / price_s.iloc[0]) - 1) * 100
                max_price = price_s.max()
                min_price = price_s.min()
                ann_vol   = price_s.pct_change().std() * np.sqrt(252) * 100

                # Metrics
                mc1, mc2, mc3, mc4 = st.columns(4)
                color_v = COLORS.get(vis_ticker, "#3182ce")
                with mc1:
                    st.markdown(f"""<div class="metric-card">
                        <div class="label">Total Return</div>
                        <div class="value" style="color:{'#38a169' if total_ret>0 else '#e53e3e'};">
                            {total_ret:+.1f}%</div>
                        <div class="delta">Jan 2015 → Mar 2026</div>
                    </div>""", unsafe_allow_html=True)
                with mc2:
                    st.markdown(f"""<div class="metric-card">
                        <div class="label">All-Time High</div>
                        <div class="value" style="color:{color_v};">${max_price:.2f}</div>
                        <div class="delta">{price_s.idxmax().strftime('%b %Y')}</div>
                    </div>""", unsafe_allow_html=True)
                with mc3:
                    st.markdown(f"""<div class="metric-card">
                        <div class="label">All-Time Low</div>
                        <div class="value" style="color:{color_v};">${min_price:.2f}</div>
                        <div class="delta">{price_s.idxmin().strftime('%b %Y')}</div>
                    </div>""", unsafe_allow_html=True)
                with mc4:
                    st.markdown(f"""<div class="metric-card">
                        <div class="label">Ann. Volatility</div>
                        <div class="value" style="color:{color_v};">{ann_vol:.1f}%</div>
                        <div class="delta">Annualized std dev</div>
                    </div>""", unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # Price chart
                fig_price = go.Figure()
                fig_price.add_trace(go.Scatter(
                    x=price_s.index, y=price_s.values,
                    mode="lines", name=f"{sheet_name} Price",
                    line=dict(color=color_v, width=2),
                    fill="tozeroy",
                    fillcolor=hex_to_rgba(color_v, 0.08),
                ))
                # COVID shading
                fig_price.add_vrect(x0="2020-02-01", x1="2020-06-01",
                    fillcolor="red", opacity=0.06, line_width=0,
                    annotation_text="COVID-19 Crash",
                    annotation_position="top left",
                    annotation_font_size=10)
                # 2022 Bear
                fig_price.add_vrect(x0="2022-01-01", x1="2022-12-31",
                    fillcolor="orange", opacity=0.06, line_width=0,
                    annotation_text="2022 Bear Market",
                    annotation_position="top left",
                    annotation_font_size=10)
                # ATH line
                fig_price.add_hline(
                    y=max_price, line_dash="dot", line_color="gray",
                    line_width=1, opacity=0.5,
                    annotation_text=f"ATH ${max_price:.2f}",
                    annotation_position="right",
                    annotation_font_size=9)

                fig_price.update_layout(
                    title=dict(
                        text=f"{sheet_name} ({vis_ticker}) — Historical Price (2015–2026)",
                        font=dict(family="Syne", size=16, color="#1a202c")
                    ),
                    xaxis_title="Date",
                    yaxis_title="Price (USD)",
                    height=480,
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    hovermode="x unified",
                    yaxis=dict(tickprefix="$", gridcolor="#f5f5f5"),
                    xaxis=dict(gridcolor="#f5f5f5"),
                    margin=dict(t=70, b=50, l=70, r=30),
                    legend=dict(orientation="h"),
                    showlegend=True,
                )
                st.plotly_chart(fig_price, use_container_width=True)

                insight_box(
                    f"{sheet_name} delivered a {total_ret:+.1f}% total return from January 2015 "
                    f"to March 2026, with an all-time high of ${max_price:.2f} "
                    f"and annualized volatility of {ann_vol:.1f}%."
                )
            else:
                st.warning(f"Price data not available for {vis_ticker}.")
    else:
        st.info("📁 Upload the data ZIP file to view stock price charts.")



# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — ASK US
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💬  Ask Us":
    ask_us_app.run()


