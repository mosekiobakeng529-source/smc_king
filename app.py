import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timezone
from io import BytesIO
import json
import time

# ============================================================
# SMC KING - Android-first Streamlit analysis application
# Works with uploaded OHLC CSV files. No fake live connection.
# ============================================================

OWNER_GMAIL = "mosekiobakeng529@gmail.com"

st.set_page_config(
    page_title="SMC KING | Scalper AI",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --gold:#e0bd70; --gold2:#ffe3a0; --ink:#080a0d; --panel:#111720; --muted:#c0c8d3; }
html, body, [class*="css"] { font-family:'Manrope',sans-serif; font-size:17px; }
.stApp { color:#f7f8fa; background:radial-gradient(ellipse at 12% 8%,rgba(214,180,106,.12),transparent 34%),radial-gradient(ellipse at 88% 22%,rgba(67,105,139,.10),transparent 30%),linear-gradient(135deg,#07090c 0%,#10141a 48%,#080a0d 100%); }
.stApp:before { content:"";position:fixed;inset:-40%;pointer-events:none;z-index:0;background:repeating-linear-gradient(115deg,transparent 0 90px,rgba(214,180,106,.025) 91px 93px,transparent 94px 180px);animation:drift 24s linear infinite; }
@keyframes drift { from{transform:translate3d(-2%,0,0) rotate(0deg)} to{transform:translate3d(2%,0,0) rotate(3deg)} }
.block-container { max-width:1250px;padding:1.1rem 1.15rem 3rem;position:relative;z-index:1; }
h1,h2,h3,h4 { color:#fff !important;letter-spacing:-.025em; }
h1 {font-size:2.15rem !important} h2 {font-size:1.8rem !important} h3 {font-size:1.45rem !important} h4 {font-size:1.2rem !important}
p,li,label,.stMarkdown,.stCaption,.stAlert {font-size:1.08rem;line-height:1.75;color:#f0f3f7}
.king-brand {color:var(--gold2);font-size:13px;letter-spacing:.2em;font-weight:800}
.king-title {font-size:clamp(32px,6vw,54px);line-height:1.08;font-weight:800;letter-spacing:-.055em;margin:.25rem 0}
.king-sub {color:#c1c9d4;letter-spacing:.12em;font-size:12px;line-height:1.6}
.panel {background:linear-gradient(145deg,rgba(25,32,42,.98),rgba(13,18,25,.98));border:1px solid rgba(224,189,112,.32);border-radius:18px;padding:20px;box-shadow:0 12px 36px rgba(0,0,0,.28);margin-bottom:14px}
.metric-label {color:#c2cad5;font-size:12px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;line-height:1.5}
.metric-value {color:#ffe1a0;font-size:clamp(25px,4vw,34px);font-weight:800;margin-top:7px;line-height:1.2;overflow-wrap:anywhere}
.muted {color:#d5dce6;font-size:15px;line-height:1.65}
.gold {color:#ffe1a0}
div.stButton>button,div.stDownloadButton>button,button[kind="primary"],button[kind="secondary"] {border:1px solid rgba(224,189,112,.72);border-radius:13px;background:linear-gradient(135deg,#e4c47b,#b18d48);color:#101216;font-weight:800;min-height:52px;padding: .65rem 1rem;font-size:16px;white-space:normal;line-height:1.3}
div.stButton>button:hover,div.stDownloadButton>button:hover {border-color:#fff0c6;color:#080a0d;background:#f3dda7}
.stTextInput input,.stNumberInput input,.stSelectbox div[data-baseweb="select"],.stTextArea textarea {background:#151c26!important;color:#fff!important;font-size:16px!important;min-height:46px;border-color:#657080!important}
.stTextInput label,.stNumberInput label,.stSelectbox label,.stTextArea label,.stSlider label,.stFileUploader label {color:#f1f3f6!important;font-size:15px!important;font-weight:700!important}
[data-testid="stFileUploader"] {background:rgba(21,28,38,.9);border:1px dashed rgba(224,189,112,.55);border-radius:15px;padding:14px}
[data-testid="stTabs"] button {color:#f0f3f7;font-size:15px;font-weight:800;padding:14px 11px}
[data-testid="stAlert"] {border-radius:14px;padding:14px 16px}
[data-testid="stMetricValue"] {font-size:27px!important;color:#ffe1a0!important}
[data-testid="stDataFrame"] {font-size:14px}
hr {border-color:rgba(224,189,112,.24)}
footer {visibility:hidden}
@media(max-width:700px) {
 .block-container {padding:.8rem .8rem 2.5rem}
 h1 {font-size:1.8rem!important} h2 {font-size:1.55rem!important} h3 {font-size:1.28rem!important}
 p,li,.stMarkdown,.stAlert {font-size:16px;line-height:1.8}
 .panel {padding:16px;border-radius:15px}
 .metric-label {font-size:11px}
 .metric-value {font-size:25px}
 .king-sub {font-size:11px;letter-spacing:.08em}
 [data-testid="stTabs"] [role="tablist"] {gap:4px;flex-wrap:wrap}
 [data-testid="stTabs"] button {font-size:13px;padding:11px 8px}
 div.stButton>button,div.stDownloadButton>button {width:100%;min-height:54px;font-size:16px}
 [data-testid="stPlotlyChart"] {overflow-x:auto}
}
</style>
""", unsafe_allow_html=True)

# ---------- Session state ----------
defaults = {
    "logged_in": False, "login_time": None, "journal": [],
    "analysis_history": [], "last_result": None, "last_df": None,
    "deriv_token": "", "deriv_app_id": "", "deriv_balance": None
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------- Login (preserves the original email-only behaviour) ----------
if not st.session_state.logged_in:
    st.markdown('<div class="king-brand">PRIVATE TRADING INTELLIGENCE</div>', unsafe_allow_html=True)
    st.markdown('<div class="king-title">SMC <span style="color:#d6b46a">KING</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="king-sub">SCALPER AI · STRUCTURE · LIQUIDITY · PRECISION</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    with st.container(border=True):
        st.subheader("Owner access")
        email = st.text_input("Owner Gmail", placeholder="Enter owner Gmail")
        if st.button("UNLOCK DASHBOARD", use_container_width=True):
            if email.strip().lower() == OWNER_GMAIL.lower():
                st.session_state.logged_in = True
                st.session_state.login_time = datetime.now().timestamp()
                st.rerun()
            else:
                st.error("Access denied. Check the Gmail address.")
    st.caption("Security note: this preserves the original email-only gate. It is not strong authentication for a public production app.")
    st.stop()

# Session expires after 24 hours
if st.session_state.login_time and datetime.now().timestamp() - st.session_state.login_time > 86400:
    st.session_state.logged_in = False
    st.session_state.login_time = None
    st.rerun()

# ---------- Helpers ----------
def normalise_columns(df):
    df = df.copy()
    df.columns = [str(c).strip().lower().replace("<", "").replace(">", "").replace(" ", "_") for c in df.columns]
    aliases = {
        "date": "time", "datetime": "time", "timestamp": "time",
        "tickvol": "volume", "tick_volume": "volume", "vol": "volume",
        "o": "open", "h": "high", "l": "low", "c": "close"
    }
    df = df.rename(columns={c: aliases.get(c, c) for c in df.columns})
    required = ["open", "high", "low", "close"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("CSV is missing required columns: " + ", ".join(missing))
    for c in required:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    if "volume" in df.columns:
        df["volume"] = pd.to_numeric(df["volume"], errors="coerce")
    if "time" in df.columns:
        df["time"] = pd.to_datetime(df["time"], errors="coerce")
    else:
        df["time"] = np.arange(len(df))
    df = df.dropna(subset=required).reset_index(drop=True)
    df = df[(df["high"] >= df["low"]) & (df["high"] >= df[["open","close"]].max(axis=1)) &
            (df["low"] <= df[["open","close"]].min(axis=1))]
    if len(df) < 30:
        raise ValueError("Please upload at least 30 valid candles. 100–500 candles is better.")
    return df.reset_index(drop=True)

def swings(df, left=2, right=2):
    highs, lows = [], []
    for i in range(left, len(df)-right):
        h = df.high.iloc[i]
        l = df.low.iloc[i]
        if h >= df.high.iloc[i-left:i+right+1].max() and (df.high.iloc[i-left:i+right+1] == h).sum() == 1:
            highs.append((i, float(h)))
        if l <= df.low.iloc[i-left:i+right+1].min() and (df.low.iloc[i-left:i+right+1] == l).sum() == 1:
            lows.append((i, float(l)))
    return highs, lows

def analyse_smc(df, swing_left=2, swing_right=2, sweep_lookback=20):
    sh, sl = swings(df, swing_left, swing_right)
    last = len(df)-1
    current = df.iloc[last]
    close = float(current.close)
    events = []
    zones = []
    structure = "UNCONFIRMED"
    bias = "NEUTRAL"

    # Use confirmed pivots only (right-side candles have already closed).
    prior_highs = [(i,p) for i,p in sh if i < last]
    prior_lows = [(i,p) for i,p in sl if i < last]
    latest_high = prior_highs[-1] if prior_highs else None
    latest_low = prior_lows[-1] if prior_lows else None

    # Break of structure / change of character based on the latest confirmed swing.
    if latest_high and close > latest_high[1]:
        structure = "BULLISH BOS"
        bias = "BULLISH"
        events.append(("BOS", "Bullish", latest_high[1], last))
    elif latest_low and close < latest_low[1]:
        structure = "BEARISH BOS"
        bias = "BEARISH"
        events.append(("BOS", "Bearish", latest_low[1], last))
    else:
        # Determine recent directional context from the two latest closes vs pivots.
        if latest_high and latest_low:
            prior_close = float(df.close.iloc[max(0,last-5)])
            if close > prior_close:
                bias = "BULLISH"
            elif close < prior_close:
                bias = "BEARISH"

    # Liquidity sweep: pierce recent prior extreme then close back inside.
    start = max(0, last-sweep_lookback)
    prev = df.iloc[start:last]
    if len(prev):
        ref_high = float(prev.high.max())
        ref_low = float(prev.low.min())
        if float(current.high) > ref_high and close < ref_high:
            events.append(("Liquidity sweep", "Buy-side swept; close returned below", ref_high, last))
        if float(current.low) < ref_low and close > ref_low:
            events.append(("Liquidity sweep", "Sell-side swept; close returned above", ref_low, last))

    # FVG: 3-candle imbalance, scan recent completed candles.
    for i in range(max(2, last-30), last+1):
        a = df.iloc[i-2]
        c = df.iloc[i]
        if float(a.high) < float(c.low):
            zones.append({"type":"Bullish FVG","low":float(a.high),"high":float(c.low),"index":i})
        if float(a.low) > float(c.high):
            zones.append({"type":"Bearish FVG","low":float(c.high),"high":float(a.low),"index":i})

    # Simple OB candidate: last opposite candle before a confirmed close beyond recent swing.
    if structure == "BULLISH BOS" and latest_high:
        for i in range(last-1, max(-1,last-12), -1):
            candle = df.iloc[i]
            if candle.close < candle.open:
                zones.append({"type":"Bullish order block","low":float(candle.low),"high":float(candle.high),"index":i})
                break
    elif structure == "BEARISH BOS" and latest_low:
        for i in range(last-1, max(-1,last-12), -1):
            candle = df.iloc[i]
            if candle.close > candle.open:
                zones.append({"type":"Bearish order block","low":float(candle.low),"high":float(candle.high),"index":i})
                break

    # Retest check: current close is inside any recent zone.
    active_zones = [z for z in zones if z["index"] >= max(0,last-30)]
    retests = [z for z in active_zones if z["low"] <= close <= z["high"]]
    if retests:
        events.append(("Retest", "Current close is inside a detected zone", close, last))

    # Premium/discount using latest visible dealing range from confirmed swing pair.
    dealing_low = latest_low[1] if latest_low else float(df.low.tail(50).min())
    dealing_high = latest_high[1] if latest_high else float(df.high.tail(50).max())
    if dealing_high > dealing_low:
        midpoint = (dealing_high + dealing_low)/2
        location = "DISCOUNT" if close < midpoint else "PREMIUM"
    else:
        midpoint, location = close, "UNKNOWN"

    # Transparent checklist score; not a probability or guarantee.
    checks = {
        "Directional structure": structure in ("BULLISH BOS","BEARISH BOS"),
        "Liquidity sweep": any(e[0] == "Liquidity sweep" for e in events),
        "FVG available": any("FVG" in z["type"] for z in zones),
        "Order block available": any("order block" in z["type"] for z in zones),
        "Retest": bool(retests)
    }
    score = sum(checks.values())
    if score >= 3:
        status = "SETUP TO REVIEW"
    elif score == 2:
        status = "WAIT FOR CONFIRMATION"
    else:
        status = "NO COMPLETE SETUP"

    return {
        "bias":bias, "structure":structure, "events":events, "zones":active_zones,
        "retests":retests, "checks":checks, "score":score, "status":status,
        "midpoint":midpoint, "location":location, "last_close":close,
        "latest_high":latest_high, "latest_low":latest_low
    }

def make_chart(df, result):
    plot = df.tail(120).copy()
    x = plot["time"].astype(str) if not np.issubdtype(plot["time"].dtype, np.number) else plot["time"]
    fig = go.Figure(data=[go.Candlestick(
        x=x, open=plot.open, high=plot.high, low=plot.low, close=plot.close,
        name="Price"
    )])
    for z in result["zones"][-8:]:
        fig.add_hrect(y0=z["low"], y1=z["high"], opacity=.15,
                      line_width=1, annotation_text=z["type"], annotation_position="top left")
    fig.add_hline(y=result["midpoint"], line_dash="dot", annotation_text="Range midpoint")
    fig.update_layout(
        template="plotly_dark", height=480, margin=dict(l=10,r=10,t=25,b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(8,10,13,0.8)",
        xaxis_rangeslider_visible=False, legend=dict(orientation="h")
    )
    return fig

# ---------- Deriv API helpers (real requests; no simulated account data) ----------
def deriv_request(app_id, payload, token=None, timeout=12):
    """Make one Deriv WebSocket request. Requires websocket-client."""
    try:
        import websocket
    except ImportError as exc:
        raise RuntimeError("websocket-client is missing. Install requirements.txt again.") from exc
    url = f"wss://ws.derivws.com/websockets/v3?app_id={int(app_id)}"
    ws = websocket.create_connection(url, timeout=timeout, enable_multithread=False)
    try:
        if token:
            ws.send(json.dumps({"authorize": token}))
            auth = json.loads(ws.recv())
            if auth.get("error"):
                raise RuntimeError(auth["error"].get("message", "Deriv authorization failed"))
        ws.send(json.dumps(payload))
        response = json.loads(ws.recv())
        if response.get("error"):
            raise RuntimeError(response["error"].get("message", "Deriv request failed"))
        return response
    finally:
        ws.close()


def money(value, currency=""):
    try:
        return f"{currency} {float(value):,.2f}".strip()
    except Exception:
        return "Not available"

# ---------- Header ----------
left, right = st.columns([3,1])
with left:
    st.markdown('<div class="king-brand">PRIVATE TRADING INTELLIGENCE</div>', unsafe_allow_html=True)
    st.markdown('<div class="king-title">SMC <span style="color:#d6b46a">KING</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="king-sub">SCALPER AI · MARKET STRUCTURE · LIQUIDITY</div>', unsafe_allow_html=True)
with right:
    st.markdown('<div class="panel"><div class="metric-label">SYSTEM MODE</div><div class="metric-value" style="font-size:17px">ANALYSIS</div><div class="muted">Offline data upload</div></div>', unsafe_allow_html=True)

tabs = st.tabs(["DASHBOARD", "DERIV LIVE", "SMC ANALYSIS", "TRADE PLAN", "BACKTEST", "TRADE JOURNAL", "SETTINGS"])

# ---------- Dashboard ----------
with tabs[0]:
    st.markdown("### Command centre")
    a,b,c,d = st.columns(4)
    with a:
        st.markdown(f'<div class="panel"><div class="metric-label">ANALYSES SAVED</div><div class="metric-value">{len(st.session_state.analysis_history)}</div></div>', unsafe_allow_html=True)
    with b:
        st.markdown(f'<div class="panel"><div class="metric-label">JOURNAL TRADES</div><div class="metric-value">{len(st.session_state.journal)}</div></div>', unsafe_allow_html=True)
    with c:
        wins = sum(1 for t in st.session_state.journal if t.get("result")=="Win")
        total_closed = sum(1 for t in st.session_state.journal if t.get("result") in ("Win","Loss"))
        wr = (wins/total_closed*100) if total_closed else 0
        st.markdown(f'<div class="panel"><div class="metric-label">RECORDED WIN RATE</div><div class="metric-value">{wr:.1f}%</div></div>', unsafe_allow_html=True)
    with d:
        st.markdown(f'<div class="panel"><div class="metric-label">DATA STATUS</div><div class="metric-value" style="font-size:17px">UPLOAD</div></div>', unsafe_allow_html=True)
    st.info("Upload historical OHLC candles for the SMC engine. Use DERIV LIVE for a real Deriv account authorization/balance check and live quote request. This build does not submit broker orders.")
    st.markdown("#### Start an analysis")
    st.write("Open **SMC ANALYSIS**, upload an MT5-exported OHLC CSV, and run the engine.")

# ---------- Deriv live account and market data ----------
with tabs[1]:
    st.markdown("### Deriv live connection")
    st.write("Connect using a Deriv API token. Your token is kept only in this Streamlit session and is not written into the source code.")
    with st.form("deriv_connect_form"):
        app_id = st.text_input("Deriv App ID", value="", placeholder="Enter your Deriv application ID")
        api_token = st.text_input("Deriv API token", type="password", placeholder="Paste a token with read-only permissions")
        connect = st.form_submit_button("CONNECT & CHECK ACCOUNT", use_container_width=True)
    if connect:
        if not app_id.strip().isdigit() or not api_token.strip():
            st.error("Enter your Deriv App ID and API token.")
        else:
            with st.spinner("Checking your Deriv authorization and account balance..."):
                try:
                    response = deriv_request(app_id.strip(), {"balance": 1, "subscribe": 0}, api_token.strip())
                    bal = response.get("balance", {})
                    st.session_state.deriv_app_id = app_id.strip()
                    st.session_state.deriv_token = api_token.strip()
                    st.session_state.deriv_balance = bal
                    st.success("Deriv account authorized. Balance retrieved from Deriv.")
                except Exception as exc:
                    st.session_state.deriv_token = ""
                    st.error(f"Connection failed: {exc}")
    if st.session_state.get("deriv_balance"):
        bal = st.session_state.deriv_balance
        st.markdown(f'<div class="panel"><div class="metric-label">LIVE DERIV ACCOUNT BALANCE</div><div class="metric-value">{money(bal.get("balance"), bal.get("currency", ""))}</div><div class="muted">Account: {bal.get("loginid", "Authorized account")} · Retrieved from Deriv</div></div>', unsafe_allow_html=True)
        if st.button("REFRESH ACCOUNT BALANCE", use_container_width=True):
            try:
                response = deriv_request(st.session_state.deriv_app_id, {"balance": 1, "subscribe": 0}, st.session_state.deriv_token)
                st.session_state.deriv_balance = response.get("balance", {})
                st.rerun()
            except Exception as exc:
                st.error(f"Balance refresh failed: {exc}")
        st.warning("Use a read-only API token for this connection check. This screen does not submit trades or request trading permissions.")
    else:
        st.info("Not connected. No balance or live account data available. Please connect your Deriv account.")
