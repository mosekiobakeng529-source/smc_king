import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timezone
from io import BytesIO
import json
import time

# ============================================================
# SMC KING - Deriv Auto Desk upgrade (Android-first Streamlit application)
# Works with uploaded OHLC CSV files. No fake live connection.
# ============================================================

OWNER_GMAIL = "mosekiobakeng529@gmail.com"

st.set_page_config(
    page_title="SMC KING | Deriv Auto Desk",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --gold:#39a9ff; --gold2:#8bd5ff; --ink:#080a0d; --panel:#111720; --muted:#c0c8d3; }
html, body, [class*="css"] { font-family:'Manrope',sans-serif; font-size:17px; }
.stApp { color:#f7f8fa; background:radial-gradient(ellipse at 12% 8%,rgba(30,125,220,.16),transparent 34%),radial-gradient(ellipse at 88% 22%,rgba(67,105,139,.10),transparent 30%),linear-gradient(135deg,#07090c 0%,#10141a 48%,#080a0d 100%); }
.stApp:before { content:"";position:fixed;inset:-40%;pointer-events:none;z-index:0;background:repeating-linear-gradient(115deg,transparent 0 90px,rgba(50,155,255,.035) 91px 93px,transparent 94px 180px);animation:drift 24s linear infinite; }
@keyframes drift { from{transform:translate3d(-2%,0,0) rotate(0deg)} to{transform:translate3d(2%,0,0) rotate(3deg)} }
.block-container { max-width:1250px;padding:1.1rem 1.15rem 3rem;position:relative;z-index:1; }
h1,h2,h3,h4 { color:#fff !important;letter-spacing:-.025em; }
h1 {font-size:2.15rem !important} h2 {font-size:1.8rem !important} h3 {font-size:1.45rem !important} h4 {font-size:1.2rem !important}
p,li,label,.stMarkdown,.stCaption,.stAlert {font-size:1.08rem;line-height:1.75;color:#f0f3f7}
.king-brand {color:var(--gold2);font-size:13px;letter-spacing:.2em;font-weight:800}
.king-title {font-size:clamp(32px,6vw,54px);line-height:1.08;font-weight:800;letter-spacing:-.055em;margin:.25rem 0}
.king-sub {color:#c1c9d4;letter-spacing:.12em;font-size:12px;line-height:1.6}
.panel {background:linear-gradient(145deg,rgba(25,32,42,.98),rgba(13,18,25,.98));border:1px solid rgba(50,145,255,.34);border-radius:18px;padding:20px;box-shadow:0 12px 36px rgba(0,0,0,.28);margin-bottom:14px}
.metric-label {color:#c2cad5;font-size:12px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;line-height:1.5}
.metric-value {color:#8bd5ff;font-size:clamp(25px,4vw,34px);font-weight:800;margin-top:7px;line-height:1.2;overflow-wrap:anywhere}
.muted {color:#d5dce6;font-size:15px;line-height:1.65}
.gold {color:#8bd5ff}
div.stButton>button,div.stDownloadButton>button,button[kind="primary"],button[kind="secondary"] {border:1px solid rgba(70,170,255,.8);border-radius:13px;background:linear-gradient(135deg,#249bff,#1263b5);color:#101216;font-weight:800;min-height:52px;padding: .65rem 1rem;font-size:16px;white-space:normal;line-height:1.3}
div.stButton>button:hover,div.stDownloadButton>button:hover {border-color:#d7f1ff;color:#080a0d;background:#d7f1ff}
.stTextInput input,.stNumberInput input,.stSelectbox div[data-baseweb="select"],.stTextArea textarea {background:#151c26!important;color:#fff!important;font-size:16px!important;min-height:46px;border-color:#657080!important}
.stTextInput label,.stNumberInput label,.stSelectbox label,.stTextArea label,.stSlider label,.stFileUploader label {color:#f1f3f6!important;font-size:15px!important;font-weight:700!important}
[data-testid="stFileUploader"] {background:rgba(21,28,38,.9);border:1px dashed rgba(70,170,255,.55);border-radius:15px;padding:14px}
[data-testid="stTabs"] button {color:#f0f3f7;font-size:15px;font-weight:800;padding:14px 11px}
[data-testid="stAlert"] {border-radius:14px;padding:14px 16px}
[data-testid="stMetricValue"] {font-size:27px!important;color:#8bd5ff!important}
[data-testid="stDataFrame"] {font-size:14px}
hr {border-color:rgba(70,170,255,.24)}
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
    "deriv_token": "", "deriv_app_id": "", "deriv_account_id": "", "deriv_account_type": "",
    "deriv_accounts": [], "deriv_balance": None,
    "deriv_symbols": [], "auto_running": False, "auto_trades": [], "auto_last_candle": None, "pending_deriv_trade": None
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------- Login (preserves the original email-only behaviour) ----------
if not st.session_state.logged_in:
    st.markdown('<div class="king-brand">PRIVATE TRADING INTELLIGENCE</div>', unsafe_allow_html=True)
    st.markdown('<div class="king-title">SMC <span style="color:#39a9ff">KING</span></div>', unsafe_allow_html=True)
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
    if pd.api.types.is_numeric_dtype(plot["time"]):
        x = plot["time"]
    else:
        x = pd.to_datetime(plot["time"], utc=True, errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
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

# ---------- Deriv API helpers (current REST + OTP WebSocket flow) ----------
def deriv_rest(app_id, token, method, path, timeout=15):
    """Call Deriv's current REST API. PAT requests require Deriv-App-ID."""
    try:
        import requests
    except ImportError as exc:
        raise RuntimeError("The requests package is missing. Add requests to requirements.txt.") from exc
    url = "https://api.derivws.com" + path
    headers = {"Authorization": f"Bearer {token}", "Deriv-App-ID": str(app_id), "Content-Type": "application/json"}
    response = requests.request(method.upper(), url, headers=headers, timeout=timeout)
    try:
        body = response.json()
    except Exception:
        body = {"message": response.text[:500]}
    if not response.ok:
        errors = body.get("errors") or []
        detail = errors[0].get("message") if errors else body.get("message") or response.reason
        raise RuntimeError(f"Deriv REST {response.status_code}: {detail}")
    return body


def deriv_request(app_id, payload, token=None, timeout=12):
    """Send one request to Deriv's current Options WebSocket API.

    Public market-data requests use the public endpoint. Account-scoped requests
    obtain a fresh one-time WebSocket URL for the selected REAL Options account.
    No legacy direct-authorize token flow is used.
    """
    try:
        import websocket
    except ImportError as exc:
        raise RuntimeError("websocket-client is missing. Add websocket-client to requirements.txt.") from exc
    if token:
        account_id = st.session_state.get("deriv_account_id")
        if not account_id:
            raise RuntimeError("No real Deriv Options account is selected. Reconnect and select your real account.")
        otp_result = deriv_rest(app_id, token, "POST", f"/trading/v1/options/accounts/{account_id}/otp")
        ws_url = (otp_result.get("data") or {}).get("url")
        if not ws_url:
            raise RuntimeError("Deriv did not return an authenticated WebSocket URL.")
    else:
        ws_url = "wss://api.derivws.com/trading/v1/options/ws/public"
    ws = websocket.create_connection(ws_url, timeout=timeout, enable_multithread=False)
    try:
        ws.settimeout(timeout)
        ws.send(json.dumps(payload))
        # Ignore unrelated subscription messages until the matching response/error arrives.
        request_id = payload.get("req_id")
        deadline = time.time() + timeout
        while time.time() < deadline:
            response = json.loads(ws.recv())
            if response.get("error"):
                err = response["error"]
                raise RuntimeError(err.get("message", "Deriv request failed"))
            if request_id is None or response.get("req_id") == request_id or any(k in response for k in ("balance", "proposal", "buy", "candles", "history", "active_symbols", "tick")):
                return response
        raise TimeoutError("Deriv did not respond before the request timed out.")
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
    st.markdown('<div class="king-title">SMC <span style="color:#39a9ff">KING</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="king-sub">SCALPER AI · MARKET STRUCTURE · LIQUIDITY</div>', unsafe_allow_html=True)
with right:
    live_connected = bool(st.session_state.get("deriv_token") and st.session_state.get("deriv_app_id") and st.session_state.get("deriv_account_id"))
    mode_label = "DERIV REAL CONNECTED" if live_connected else "NOT CONNECTED"
    mode_note = "Verified real Options account" if live_connected else "Connect your Deriv real account"
    st.markdown(f'<div class="panel"><div class="metric-label">SYSTEM MODE</div><div class="metric-value" style="font-size:17px">{mode_label}</div><div class="muted">{mode_note}</div></div>', unsafe_allow_html=True)

tabs = st.tabs(["DASHBOARD", "DERIV LIVE", "SMC ANALYSIS", "TRADE PLAN", "BACKTEST", "TRADE JOURNAL", "SETTINGS", "AUTO DESK"])

# ---------- Dashboard ----------
with tabs[0]:
    st.markdown("### Command centre")
    st.markdown('<div class="muted">DERIV OPTIONS TERMINAL · SMC MARKET INTELLIGENCE · USER-CONTROLLED EXECUTION</div>', unsafe_allow_html=True)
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
        data_status = "DERIV LIVE" if live_connected else "NOT CONNECTED"
        st.markdown(f'<div class="panel"><div class="metric-label">DATA STATUS</div><div class="metric-value" style="font-size:17px">{data_status}</div></div>', unsafe_allow_html=True)
    st.info("Use AUTO DESK to load Deriv markets, select the exact market yourself, inspect live candles and optionally arm the SMC execution engine. Trading is OFF until you explicitly start it.")
    st.markdown("#### Start an analysis")
    st.write("Open **AUTO DESK** to choose a live Deriv market, or use **SMC ANALYSIS** to inspect historical OHLC files.")

# ---------- Deriv live account and market data ----------
with tabs[1]:
    st.markdown("### Deriv live connection")
    st.write("Connect to Deriv using a current Personal Access Token (PAT) with the trade permission. The app uses Deriv's current REST account lookup and one-time WebSocket authentication. Never paste your token into chat or source code.")
    with st.form("deriv_connect_form"):
        app_id = st.text_input("Deriv App ID", value="", placeholder="Enter your current Deriv App ID")
        api_token = st.text_input("Deriv Personal Access Token", type="password", placeholder="PAT with trade permission")
        connect = st.form_submit_button("CONNECT TO DERIV REAL ACCOUNT", use_container_width=True)
    if connect:
        if not app_id.strip().isdigit() or not api_token.strip():
            st.error("Enter your Deriv App ID and Personal Access Token.")
        else:
            with st.spinner("Verifying your Deriv credentials and retrieving your accounts..."):
                try:
                    account_response = deriv_rest(app_id.strip(), api_token.strip(), "GET", "/trading/v1/options/accounts")
                    account_data = account_response.get("data", [])
                    if isinstance(account_data, dict):
                        account_data = [account_data]
                    real_accounts = [a for a in account_data if str(a.get("account_type", "")).lower() == "real" and a.get("account_id")]
                    if not real_accounts:
                        raise RuntimeError("Deriv returned no REAL Options account for this token. No demo account will be selected automatically.")
                    st.session_state.deriv_app_id = app_id.strip()
                    st.session_state.deriv_token = api_token.strip()
                    st.session_state.deriv_accounts = real_accounts
                    st.session_state.deriv_account_id = real_accounts[0]["account_id"]
                    st.session_state.deriv_account_type = "real"
                    # Generate OTP and verify a real authenticated balance request before declaring connected.
                    verified = deriv_request(app_id.strip(), {"balance": 1, "subscribe": 0}, api_token.strip())
                    bal = verified.get("balance", {})
                    if not bal or bal.get("loginid") not in (None, real_accounts[0]["account_id"]):
                        # Some account responses identify the login differently; a returned balance is still required.
                        if not bal:
                            raise RuntimeError("Authenticated WebSocket did not return a real account balance.")
                    st.session_state.deriv_balance = bal
                    st.success("Deriv REAL account authenticated. Account balance was returned by Deriv.")
                except Exception as exc:
                    st.session_state.deriv_token = ""
                    st.session_state.deriv_account_id = ""
                    st.session_state.deriv_balance = None
                    st.error(f"Connection failed: {exc}")
    if st.session_state.get("deriv_token") and st.session_state.get("deriv_accounts"):
        account_options = st.session_state.deriv_accounts
        account_labels = [f"{a.get('account_id')} · REAL · {a.get('currency', '')} · {a.get('status', '')}" for a in account_options]
        current_id = st.session_state.get("deriv_account_id")
        current_index = next((i for i,a in enumerate(account_options) if a.get("account_id") == current_id), 0)
        chosen_account_label = st.selectbox("Verified Deriv account", account_labels, index=current_index, key="deriv_real_account_choice")
        chosen_account = account_options[account_labels.index(chosen_account_label)]
        if chosen_account.get("account_id") != current_id:
            st.session_state.deriv_account_id = chosen_account.get("account_id")
            st.session_state.deriv_balance = None
            st.info("Account changed. Refresh the balance to verify the selected account before trading.")
        if st.session_state.get("deriv_balance"):
            bal = st.session_state.deriv_balance
            st.markdown(f'<div class="panel"><div class="metric-label">LIVE DERIV REAL ACCOUNT BALANCE</div><div class="metric-value">{money(bal.get("balance"), bal.get("currency", ""))}</div><div class="muted">Account: {st.session_state.deriv_account_id} · REAL · Retrieved from Deriv</div></div>', unsafe_allow_html=True)
        if st.button("REFRESH REAL ACCOUNT BALANCE", use_container_width=True):
            try:
                response = deriv_request(st.session_state.deriv_app_id, {"balance": 1, "subscribe": 0}, st.session_state.deriv_token)
                st.session_state.deriv_balance = response.get("balance", {})
                st.rerun()
            except Exception as exc:
                st.error(f"Balance refresh failed: {exc}")
    else:
        st.info("Not connected. No account balance or connected status is displayed until Deriv verifies the real account.")
    st.markdown("#### Live market quote")
    quote_symbol = st.text_input("Deriv market symbol", value="cryBTCUSD", help="Deriv symbol codes vary by market. If this symbol is unavailable, check the exact code in Deriv's active-symbol list.")
    if st.button("GET LIVE QUOTE", use_container_width=True):
        try:
            aid = st.session_state.get("deriv_app_id") or "0"
            tick = deriv_request(aid, {"ticks": quote_symbol.strip(), "subscribe": 0})
            q = tick.get("tick", {})
            st.markdown(f'<div class="panel"><div class="metric-label">DERIV LIVE QUOTE · {quote_symbol}</div><div class="metric-value">{float(q.get("quote")):,.2f}</div><div class="muted">Epoch: {q.get("epoch", "n/a")} · Source: Deriv WebSocket</div></div>', unsafe_allow_html=True)
        except Exception as exc:
            st.error(f"Quote request failed: {exc}. Confirm the symbol code and App ID.")

# ---------- SMC Analysis ----------
with tabs[2]:
    st.markdown("### Market structure analysis")
    st.caption("Optional historical-file analysis. The live Deriv scanner is in AUTO DESK.")
    c1,c2,c3 = st.columns(3)
    with c1:
        symbol = st.selectbox("Symbol", ["EURUSD","GBPUSD","XAUUSD (GOLD)","OTHER"])
    with c2:
        timeframe = st.selectbox("Timeframe", ["M5","M1","M15","M30","H1","H4"])
    with c3:
        profile = st.selectbox("Analysis profile", ["SAFE","MEDIUM","AGGRESSIVE"])
    uploaded = st.file_uploader("Upload an OHLC CSV file", type=["csv"], key="ohlc_upload",
                                help="Required columns: time/date (optional), open, high, low, close. Volume is optional.")
    if uploaded:
        try:
            raw = pd.read_csv(uploaded, sep=None, engine="python")
            data = normalise_columns(raw)
            st.success(f"Loaded {len(data):,} valid candles.")
            with st.expander("Preview candle data"):
                st.dataframe(data.tail(12), use_container_width=True)
            if st.button("RUN SMC ANALYSIS", use_container_width=True):
                result = analyse_smc(data)
                st.session_state.last_result = result
                st.session_state.last_df = data
                st.session_state.analysis_history.append({
                    "time":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "symbol":symbol, "timeframe":timeframe,
                    "bias":result["bias"], "structure":result["structure"],
                    "score":result["score"], "status":result["status"]
                })
                st.rerun()
        except Exception as e:
            st.error(f"Could not read this CSV: {e}")
    else:
        st.warning("Upload a CSV to run real candle-based analysis. A screenshot alone cannot provide reliable OHLC calculations.")

    if st.session_state.last_result is not None:
        r = st.session_state.last_result
        df_last = st.session_state.last_df
        st.markdown("---")
        st.markdown("### Latest analysis")
        st.info("Read this as evidence, not an instruction to trade. The checklist score counts conditions found; it is not a percentage chance of winning.")
        x1,x2,x3 = st.columns(3)
        with x1:
            st.markdown(f'<div class="panel"><div class="metric-label">MARKET BIAS</div><div class="metric-value" style="font-size:20px">{r["bias"]}</div></div>', unsafe_allow_html=True)
        with x2:
            st.markdown(f'<div class="panel"><div class="metric-label">STRUCTURE</div><div class="metric-value" style="font-size:17px">{r["structure"]}</div></div>', unsafe_allow_html=True)
        with x3:
            st.markdown(f'<div class="panel"><div class="metric-label">CHECKLIST SCORE</div><div class="metric-value">{r["score"]}/5</div></div>', unsafe_allow_html=True)
        st.warning(r["status"] + " · Checklist score is not a win probability or a trade instruction.")
        st.plotly_chart(make_chart(df_last, r), use_container_width=True)
        st.markdown("#### Evidence checklist")
        check_help = {
            "Directional structure": "A confirmed candle close has broken the latest confirmed swing high or swing low. This is the structure signal in this version of the engine.",
            "Liquidity sweep": "The latest candle moved beyond a recent range extreme and then closed back inside that range.",
            "FVG available": "A three-candle price gap was found in the recent candles. A gap is an area to inspect, not an automatic entry.",
            "Order block available": "The engine found a recent opposite-colour candle before the detected structure break. Treat it as a candidate zone that needs manual review.",
            "Retest": "The latest closing price is currently inside one of the detected recent zones. Wait for your own entry confirmation."
        }
        for name, passed in r["checks"].items():
            mark = "PASS" if passed else "NOT FOUND"
            st.markdown(
                f'<div class="panel"><div style="font-size:16px;font-weight:800;color:{"#9fe3bd" if passed else "#e8c98a"}">{mark} · {name}</div>'
                f'<div style="font-size:15px;color:#e0e5ec;line-height:1.65;margin-top:7px">{check_help[name]}</div></div>',
                unsafe_allow_html=True
            )
        st.markdown("#### Detected events")
        if r["events"]:
            for name, detail, level, idx in r["events"]:
                st.markdown(
                    f'<div class="panel"><div style="font-size:17px;font-weight:800;color:#8bd5ff">{name}</div>'
                    f'<div style="font-size:15px;color:#e4e8ee;line-height:1.65;margin:6px 0">{detail}</div>'
                    f'<div style="font-size:14px;color:#c0c8d3">Price level: {level:.5f}</div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.write("No qualifying sweep, BOS/CHoCH or retest event detected on the latest candle.")
        st.markdown("#### Detected zones")
        if r["zones"]:
            st.dataframe(pd.DataFrame([{
                "Zone":z["type"], "Low":z["low"], "High":z["high"], "Candle index":z["index"]
            } for z in r["zones"]]), use_container_width=True)
        else:
            st.write("No recent FVG or order-block candidate detected.")
        st.write(f"Range midpoint: `{r['midpoint']:.5f}` · Current location: **{r['location']}**")
        st.caption("Analysis engine: transparent rule-based OHLC calculations, not machine-learning AI. It analyses the uploaded candles only; the Deriv live quote panel is separate and does not feed this historical analysis.")

# ---------- Trade plan / readable order ticket ----------
with tabs[3]:
    st.markdown("### Trade plan & order ticket")
    st.caption("A planning and risk-check screen. It does not send orders to Deriv.")
    p1,p2 = st.columns(2)
    with p1:
        plan_symbol = st.selectbox("Market", ["BTCUSD", "EURUSD", "GBPUSD", "XAUUSD", "OTHER"], key="plan_symbol")
        plan_side = st.radio("Direction", ["BUY", "SELL"], horizontal=True, key="plan_side")
        plan_timeframe = st.selectbox("Chart timeframe", ["M1", "M5", "M15", "M30", "H1", "H4"], index=1)
    with p2:
        plan_entry = st.number_input("Entry price", min_value=0.0, value=0.0, format="%.5f", key="plan_entry")
        plan_stop = st.number_input("Stop loss", min_value=0.0, value=0.0, format="%.5f", key="plan_stop")
        plan_target = st.number_input("Take profit", min_value=0.0, value=0.0, format="%.5f", key="plan_target")
    q1,q2,q3 = st.columns(3)
    with q1:
        plan_balance = st.number_input("Account balance", min_value=0.0, value=100.0, step=10.0, key="plan_balance")
    with q2:
        plan_risk = st.number_input("Risk (%)", min_value=0.1, max_value=5.0, value=1.0, step=0.1, key="plan_risk")
    with q3:
        plan_size = st.number_input("Position size (lots / units)", min_value=0.0, value=0.0, key="plan_size")
    valid = plan_entry > 0 and plan_stop > 0 and plan_target > 0
    if valid:
        if plan_side == "BUY":
            risk_distance = plan_entry - plan_stop
            reward_distance = plan_target - plan_entry
        else:
            risk_distance = plan_stop - plan_entry
            reward_distance = plan_entry - plan_target
        if risk_distance <= 0 or reward_distance <= 0:
            st.error("Price levels do not match the selected direction. For BUY: stop below entry and target above. For SELL: stop above entry and target below.")
        else:
            rr = reward_distance / risk_distance
            risk_cash = plan_balance * plan_risk / 100
            st.markdown(f'<div class="panel"><div class="metric-label">TRADE QUALITY CHECK</div><div class="metric-value">1 : {rr:.2f} R:R</div><div class="muted">Maximum planned loss budget: {risk_cash:,.2f} account-currency units · Price distance risk: {risk_distance:g} · Reward distance: {reward_distance:g}</div></div>', unsafe_allow_html=True)
            if rr < 1.5:
                st.warning("Reward-to-risk is below 1:1.5. Review the setup before considering any trade.")
            else:
                st.success("Price geometry passes the 1:1.5 reward-to-risk screen. This does not confirm an SMC setup or guarantee an outcome.")
            st.markdown("#### Order summary")
            st.write(f"**{plan_side} {plan_symbol}** · {plan_timeframe}")
            st.write(f"Entry: **{plan_entry:g}** · Stop: **{plan_stop:g}** · Target: **{plan_target:g}**")
            st.write(f"Position size entered: **{plan_size:g}** · Risk budget: **{risk_cash:,.2f}**")
            st.info("This is a local order preview only. No broker order has been placed, and the app has not checked contract size, spread, margin, tick value or execution price.")
    else:
        st.info("Enter entry, stop-loss and take-profit prices to calculate the risk/reward check.")
    with st.expander("Before placing any order on your broker"):
        st.markdown("""- Confirm the exact broker symbol and contract specifications.
- Confirm the live quote and spread in the broker terminal.
- Confirm position size using the broker's own calculator.
- Check that the stop loss is accepted and that margin is sufficient.
- Never treat the scanner score or confidence label as a probability of profit.""")

# ---------- Backtest ----------
with tabs[4]:
    st.markdown("### Historical rule test")
    st.caption("A simple historical checklist test, not a broker execution simulator. It does not model spread, slippage or commissions.")
    bt_file = st.file_uploader("Upload a separate historical OHLC CSV", type=["csv"], key="bt_upload")
    if bt_file:
        try:
            bt_data = normalise_columns(pd.read_csv(bt_file, sep=None, engine="python"))
            hold = st.number_input("Candles to inspect after each setup", min_value=1, max_value=100, value=5)
            if st.button("RUN HISTORICAL CHECK", use_container_width=True):
                rows=[]
                # Evaluate sequential slices; only use candles available at that point.
                step=max(1, len(bt_data)//250)
                for end in range(30, len(bt_data)-int(hold), step):
                    sub=bt_data.iloc[:end+1].reset_index(drop=True)
                    res=analyse_smc(sub)
                    if res["score"] >= 3 and res["bias"] in ("BULLISH","BEARISH"):
                        entry=float(sub.close.iloc[-1])
                        future=bt_data.iloc[end+1:end+1+int(hold)]
                        if res["bias"]=="BULLISH":
                            outcome="Up" if float(future.close.iloc[-1])>entry else "Down/Flat"
                            move=float(future.close.iloc[-1])-entry
                        else:
                            outcome="Down" if float(future.close.iloc[-1])<entry else "Up/Flat"
                            move=entry-float(future.close.iloc[-1])
                        rows.append({"Candle index":end,"Bias":res["bias"],"Score":res["score"],
                                     "Entry close":entry,"Outcome":outcome,"Directional move":move})
                if rows:
                    out=pd.DataFrame(rows)
                    st.dataframe(out,use_container_width=True)
                    good=out["Outcome"].isin(["Up","Down"]).sum()
                    st.metric("Directional outcomes",f"{good}/{len(out)}",f"{good/len(out)*100:.1f}%")
                    st.caption("This is a basic close-to-close directional check, not a validated profitability or win-rate result.")
                    st.download_button("DOWNLOAD BACKTEST CSV",out.to_csv(index=False).encode(), "smc_backtest.csv","text/csv",use_container_width=True)
                else:
                    st.info("No setups met the current checklist threshold in this file.")
        except Exception as e:
            st.error(f"Backtest file error: {e}")

# ---------- Journal ----------
with tabs[5]:
    st.markdown("### Trade journal")
    with st.form("journal_form", clear_on_submit=True):
        c1,c2,c3 = st.columns(3)
        with c1:
            j_symbol=st.selectbox("Symbol",["EURUSD","GBPUSD","XAUUSD","Other"],key="j_symbol")
            j_side=st.selectbox("Direction",["Buy","Sell"])
        with c2:
            j_entry=st.number_input("Entry price", min_value=0.0, format="%.5f")
            j_exit=st.number_input("Exit price", min_value=0.0, format="%.5f")
        with c3:
            j_risk=st.number_input("Risk amount (account currency)", min_value=0.0, value=0.0)
            j_result=st.selectbox("Outcome",["Open","Win","Loss","Breakeven"])
        j_note=st.text_area("Setup notes",placeholder="Liquidity sweep, BOS, OB, FVG, reason for entry...")
        submitted=st.form_submit_button("SAVE JOURNAL ENTRY",use_container_width=True)
        if submitted:
            st.session_state.journal.append({
                "date":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"symbol":j_symbol,
                "direction":j_side,"entry":j_entry,"exit":j_exit,"risk_amount":j_risk,
                "result":j_result,"notes":j_note
            })
            st.success("Journal entry saved in this session.")
    if st.session_state.journal:
        jdf=pd.DataFrame(st.session_state.journal)
        st.dataframe(jdf,use_container_width=True)
        st.download_button("DOWNLOAD JOURNAL CSV",jdf.to_csv(index=False).encode(),"smc_king_journal.csv","text/csv",use_container_width=True)
    else:
        st.info("No trades recorded yet.")

# ---------- Settings ----------
with tabs[6]:
    st.markdown("### Risk and application settings")
    risk=st.slider("Risk per trade (%)",min_value=0.1,max_value=5.0,value=1.0,step=0.1)
    balance=st.number_input("Account balance (enter manually)",min_value=0.0,value=100.0,step=10.0)
    stop_pips=st.number_input("Stop-loss distance (pips)",min_value=0.1,value=20.0,step=0.5)
    pip_value=st.number_input("Pip value per 1.00 lot (account currency)",min_value=0.01,value=10.0,step=0.5)
    if stop_pips > 0 and pip_value > 0:
        risk_cash=balance*risk/100
        lots=risk_cash/(stop_pips*pip_value)
        st.markdown(f'<div class="panel"><div class="metric-label">ESTIMATED POSITION SIZE</div><div class="metric-value">{lots:.3f} lots</div><div class="muted">Risk budget: {risk_cash:.2f} · Uses your manual inputs and assumed pip value.</div></div>',unsafe_allow_html=True)
    st.caption("Lot size is an estimate. Contract size, tick value, account currency and symbol specifications differ by broker. Verify in your broker calculator before using.")
    st.markdown("---")
    if st.session_state.get("deriv_token") and st.session_state.get("deriv_app_id"):
        st.success("Deriv authorization was successful in this app session. Reconnect after the session expires.")
        st.write("**Market data:** Deriv live requests are available in DERIV LIVE and AUTO DESK.")
    else:
        st.info("**Connection status:** Deriv is not connected in this app session.")
        st.write("**Market data:** Live market candles are fetched from Deriv in AUTO DESK. Uploaded OHLC files are optional for historical analysis.")
    if st.button("LOG OUT",use_container_width=True):
        st.session_state.logged_in=False
        st.session_state.login_time=None
        st.rerun()

# ---------- Deriv Auto Desk: live market selection + SMC-triggered contracts ----------
with tabs[7]:
    st.markdown("### AUTO DESK")
    st.markdown('<div class="king-sub">SELECT YOUR MARKET · REVIEW THE SIGNAL · CONTROL EXECUTION</div>', unsafe_allow_html=True)
    st.warning("This bot uses Deriv Options CALL/PUT contracts. Each contract has a fixed stake and expiry; the full stake can be lost. Every purchase requires your approval.")

    connected = bool(st.session_state.get("deriv_token") and st.session_state.get("deriv_app_id") and st.session_state.get("deriv_account_id") and st.session_state.get("deriv_account_type") == "real")
    if not connected:
        st.error("Connect your Deriv account first in the DERIV LIVE tab. For real order execution, your API token needs trade permission as well as read permission.")
    else:
        st.success("Deriv REAL Options account selected. Every purchase still requires your approval.")

    m1, m2 = st.columns([1, 1])
    with m1:
        if st.button("LOAD AVAILABLE DERIV MARKETS", use_container_width=True):
            try:
                raw_symbols = deriv_request(st.session_state.deriv_app_id, {"active_symbols":"brief"})
                items = raw_symbols.get("active_symbols", [])
                parsed = []
                for item in items:
                    code = item.get("underlying_symbol") or item.get("symbol")
                    name = item.get("underlying_symbol_name") or item.get("display_name") or code
                    if code:
                        parsed.append({"label":f"{name} ({code})", "symbol":code, "name":name})
                parsed.sort(key=lambda x:x["label"].lower())
                st.session_state.deriv_symbols = parsed
                st.success(f"Loaded {len(parsed)} markets directly from Deriv.")
            except Exception as exc:
                st.error(f"Could not load Deriv markets: {exc}")
    with m2:
        if st.button("STOP AUTO TRADING", type="secondary", use_container_width=True):
            st.session_state.auto_running = False
            st.success("Auto trading stopped. No further orders will be submitted by this app.")

    symbols = st.session_state.get("deriv_symbols", [])
    if not symbols:
        st.info("Load the available markets first. The bot will not guess a symbol or choose a market for you.")
    else:
        labels = [x["label"] for x in symbols]
        # EUR/USD is the requested starting market. Match the actual symbol returned by Deriv.
        eurusd_index = next(
            (i for i, item in enumerate(symbols)
             if "EUR/USD" in item["label"].upper() or "EURUSD" in item["symbol"].upper()),
            None
        )
        if eurusd_index is None:
            st.warning("EUR/USD was not returned in Deriv's active Options markets. Choose an available market yourself; the bot will not pretend EUR/USD is available.")
        preferred_index = eurusd_index if eurusd_index is not None else 0
        st.markdown("#### Choose the market for this analysis")
        st.caption("You must press ANALYSE SELECTED MARKET each time. Changing a selection alone never starts a scan.")
        with st.form("deriv_market_analysis_form"):
            chosen_label = st.selectbox(
                "Trading market", labels,
                index=preferred_index,
                key="analysis_market_choice"
            )
            candle_minutes = st.selectbox(
                "Analysis timeframe", [1, 5, 15, 30, 60],
                index=2,
                format_func=lambda x: f"M{x}",
                key="analysis_timeframe_choice"
            )
            trade_mode = st.selectbox("Trading mode", ["Normal", "Aggressive", "Precision"], key="analysis_trade_mode")
            contract_minutes = st.selectbox(
                "Deriv contract duration", [1, 2, 3, 5, 10, 15], index=4,
                format_func=lambda x: f"{x} minute(s)", key="analysis_contract_duration"
            )
            c4, c5 = st.columns(2)
            with c4:
                stake = st.number_input("Stake per contract (account currency)", min_value=0.35, max_value=10.0, value=1.0, step=0.5, key="analysis_stake")
            with c5:
                max_trades = st.number_input("Maximum trades this session", min_value=1, max_value=20, value=3, step=1, key="analysis_max_trades")
            analyse_clicked = st.form_submit_button("ANALYSE SELECTED MARKET", use_container_width=True)

        chosen = next(x for x in symbols if x["label"] == chosen_label)
        st.markdown(
            f'<div class="panel"><div class="metric-label">CURRENT SELECTION</div>'
            f'<div class="metric-value" style="font-size:24px">{chosen["name"]}</div>'
            f'<div class="muted">Deriv symbol: {chosen["symbol"]} · M{candle_minutes} analysis · '
            f'{contract_minutes}-minute CALL/PUT contract</div></div>',
            unsafe_allow_html=True
        )

        if analyse_clicked:
            # A fresh explicit form submission is required for every new analysis.
            st.session_state.auto_live_result = None
            st.session_state.auto_live_df = None
            st.session_state.auto_live_symbol = chosen["symbol"]
            st.session_state.auto_live_timeframe = int(candle_minutes)
            try:
                hist = deriv_request(st.session_state.deriv_app_id, {
                    "ticks_history": chosen["symbol"], "count": 160, "end": "latest",
                    "style": "candles", "granularity": int(candle_minutes) * 60
                })
                candles = hist.get("candles", [])
                if len(candles) < 35:
                    st.error(f"Deriv returned only {len(candles)} candles. At least 35 are needed for this SMC scan.")
                else:
                    live_df = pd.DataFrame(candles).rename(columns={"epoch": "time"})
                    live_df["time"] = pd.to_datetime(live_df["time"], unit="s", utc=True)
                    for col in ["open", "high", "low", "close"]:
                        live_df[col] = pd.to_numeric(live_df[col], errors="coerce")
                    live_df = live_df.dropna(subset=["open", "high", "low", "close"]).reset_index(drop=True)
                    # Ignore the newest possibly-forming candle; analyse completed candles only.
                    closed_df = live_df.iloc[:-1].copy().reset_index(drop=True)
                    if len(closed_df) < 30:
                        st.error("Not enough completed candles for a reliable SMC scan.")
                    else:
                        result = analyse_smc(closed_df)
                        st.session_state.auto_live_df = closed_df
                        st.session_state.auto_live_result = result
                        st.session_state.auto_live_symbol = chosen["symbol"]
                        st.session_state.auto_live_timeframe = int(candle_minutes)
                        st.session_state.auto_live_candle = str(closed_df.time.iloc[-1])
                        st.success(f"Analysed {len(closed_df)} closed candles for {chosen['name']} on M{candle_minutes}. Latest candle: {st.session_state.auto_live_candle}")
            except Exception as exc:
                st.error(f"Live candle request failed: {exc}")

        if (st.session_state.get("auto_live_result") is not None
                and st.session_state.get("auto_live_symbol") == chosen["symbol"]
                and st.session_state.get("auto_live_timeframe") == int(candle_minutes)):
            result = st.session_state.auto_live_result
            live_df = st.session_state.auto_live_df
            a1, a2, a3 = st.columns(3)
            with a1:
                st.metric("SMC BIAS", result["bias"])
            with a2:
                st.metric("STRUCTURE", result["structure"])
            with a3:
                st.metric("CHECKLIST", f'{result["score"]}/5')
            st.info(f'{result["status"]} · Closed candle only · This score is a checklist count, not a win probability.')
            st.plotly_chart(make_chart(live_df, result), use_container_width=True)
            with st.expander("SMC evidence details"):
                for key, passed in result["checks"].items():
                    st.write(("PASS" if passed else "NOT FOUND") + " — " + key)
                if result["events"]:
                    for event in result["events"]:
                        st.write(f"{event[0]}: {event[1]} at {event[2]:.5f}")
                else:
                    st.write("No qualifying structure/sweep event was found on the latest closed candle.")

        st.markdown("#### Automatic execution controls")
        st.caption("Normal requires a stronger checklist. Aggressive accepts a lower score. Precision requires the strongest score. Deriv CALL/PUT contracts are fixed-stake Options contracts.")
        mode_threshold = {"Normal":4, "Aggressive":3, "Precision":5}[trade_mode]
        st.write(f"Current minimum SMC checklist: **{mode_threshold}/5**, plus a confirmed directional BOS.")
        st.info(f"Your selected settings allow up to {int(max_trades)} contracts. Maximum possible stake loss if all lose: {money(float(stake) * int(max_trades), st.session_state.deriv_balance.get('currency', '') if st.session_state.get('deriv_balance') else '')}.")
        st.checkbox("I understand that each contract can lose its full stake and I approve this selected market, stake, duration and trade limit", key="auto_loss_ack")
        if st.button("START SIGNAL MONITORING (TRADE APPROVAL REQUIRED)", type="primary", use_container_width=True,
                     disabled=not (connected and st.session_state.get("auto_loss_ack", False))):
            st.session_state.auto_running = True
            st.session_state.auto_market = chosen["symbol"]
            st.session_state.auto_timeframe = int(candle_minutes)*60
            st.session_state.auto_duration = int(contract_minutes)
            st.session_state.auto_stake = float(stake)
            st.session_state.auto_mode = trade_mode
            st.session_state.auto_max_trades = int(max_trades)
            st.session_state.auto_trades = st.session_state.get("auto_trades", [])
            st.session_state.auto_last_candle = None
            st.success("Signal monitoring started for your selected market. The bot will prepare proposals, but will NOT buy until you approve each trade.")

        if st.session_state.get("auto_running") and st.session_state.get("auto_market") == chosen["symbol"]:
            st.markdown('<div class="panel"><div class="metric-label">EXECUTION STATUS</div><div class="metric-value" style="font-size:22px;color:#8bd5ff">SIGNAL MONITORING</div><div class="muted">Selected market only · Every proposed trade waits for your approval · Press STOP to halt monitoring</div></div>', unsafe_allow_html=True)
            # Streamlit fragment refreshes the market scan while this page remains open.
            @st.fragment(run_every="20s")
            def automatic_monitor():
                pending = st.session_state.get("pending_deriv_trade")
                if pending:
                    st.markdown("#### Review trade before purchase")
                    st.warning("This is a real-money order proposal. Nothing is purchased unless you press APPROVE.")
                    st.write(f"**{pending['direction']}** · {pending['market']} · Stake {pending['stake']:.2f} {pending['currency']} · Duration {pending['duration']} minute(s) · Proposed price {pending['ask_price']:.2f} {pending['currency']}")
                    approve_col, reject_col = st.columns(2)
                    with approve_col:
                        if st.button("APPROVE & BUY THIS TRADE", type="primary", key="approve_pending_deriv_trade"):
                            try:
                                bought = deriv_request(st.session_state.deriv_app_id, {
                                    "buy": pending["proposal_id"], "price": pending["ask_price"]
                                }, st.session_state.deriv_token)
                                contract = bought.get("buy", {})
                                if not contract.get("contract_id"):
                                    raise RuntimeError("Deriv did not confirm a contract ID.")
                                trades = st.session_state.get("auto_trades", [])
                                trades.append({
                                    "time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                                    "market": pending["market"], "direction": pending["direction"],
                                    "stake": pending["stake"], "contract_id": contract.get("contract_id"),
                                    "buy_price": contract.get("buy_price"), "status": "BOUGHT - USER APPROVED",
                                    "signal_score": pending["signal_score"], "candle": pending["candle"]
                                })
                                st.session_state.auto_trades = trades
                                st.session_state.pending_deriv_trade = None
                                st.success(f"Deriv confirmed your approved purchase. Contract ID: {contract['contract_id']}")
                            except Exception as exc:
                                st.error(f"Deriv did not confirm the purchase: {exc}")
                                st.session_state.pending_deriv_trade = None
                    with reject_col:
                        if st.button("REJECT THIS TRADE", key="reject_pending_deriv_trade"):
                            st.session_state.pending_deriv_trade = None
                            st.info("Trade rejected. No purchase was sent to Deriv.")
                    return
                if not st.session_state.get("auto_running"):
                    st.info("Signal monitoring is stopped.")
                    return
                history = deriv_request(st.session_state.deriv_app_id, {
                    "ticks_history":st.session_state.auto_market, "count":160, "end":"latest",
                    "style":"candles", "granularity":st.session_state.auto_timeframe
                })
                fresh = pd.DataFrame(history.get("candles", []))
                if len(fresh) < 35:
                    st.warning("Waiting for enough live candles from Deriv.")
                    return
                fresh = fresh.rename(columns={"epoch":"time"})
                fresh["time"] = pd.to_datetime(fresh["time"], unit="s", utc=True)
                for col in ["open","high","low","close"]:
                    fresh[col] = pd.to_numeric(fresh[col], errors="coerce")
                fresh = fresh.dropna(subset=["open","high","low","close"]).iloc[:-1].reset_index(drop=True)
                if len(fresh) < 30:
                    st.warning("Not enough completed candles yet.")
                    return
                scan = analyse_smc(fresh)
                candle_key = str(fresh.time.iloc[-1])
                st.write(f"Last closed candle: {candle_key} · {scan['bias']} · {scan['structure']} · {scan['score']}/5")
                trades = st.session_state.get("auto_trades", [])
                if len(trades) >= int(st.session_state.auto_max_trades):
                    st.session_state.auto_running = False
                    st.warning("Session trade limit reached. Auto trading has stopped.")
                    return
                threshold = {"Normal":4, "Aggressive":3, "Precision":5}[st.session_state.auto_mode]
                direction_ok = scan["structure"] in ("BULLISH BOS", "BEARISH BOS")
                signal_ok = direction_ok and scan["score"] >= threshold
                if not signal_ok:
                    st.caption("No qualifying SMC setup. No order sent.")
                    return
                if st.session_state.get("auto_last_candle") == candle_key:
                    st.caption("This candle has already been processed. Duplicate order blocked.")
                    return
                st.session_state.auto_last_candle = candle_key
                # Prepare a real Deriv proposal, but require the user to approve each purchase.
                contract_type = "CALL" if scan["bias"] == "BULLISH" else "PUT"
                try:
                    bal = deriv_request(st.session_state.deriv_app_id, {"balance": 1, "subscribe": 0}, st.session_state.deriv_token).get("balance", {})
                    currency = bal.get("currency")
                    available_balance = float(bal.get("balance", 0) or 0)
                    requested_stake = float(st.session_state.auto_stake)
                    if not currency:
                        raise RuntimeError("Deriv did not return the account currency; proposal blocked.")
                    if requested_stake > available_balance:
                        raise RuntimeError(
                            f"Stake {requested_stake:.2f} {currency} is greater than available balance "
                            f"{available_balance:.2f} {currency}. No proposal was created."
                        )
                    proposal = deriv_request(st.session_state.deriv_app_id, {
                        "proposal": 1, "amount": requested_stake, "basis": "stake",
                        "contract_type": contract_type, "currency": currency,
                        "duration": int(st.session_state.auto_duration), "duration_unit": "m",
                        "underlying_symbol": st.session_state.auto_market
                    }, st.session_state.deriv_token)
                    offer = proposal.get("proposal", {})
                    proposal_id = offer.get("id")
                    ask_price = float(offer.get("ask_price", 0) or 0)
                    if not proposal_id or ask_price <= 0:
                        raise RuntimeError("Deriv did not return a valid proposal. No trade can be approved.")
                    st.session_state.pending_deriv_trade = {
                        "proposal_id": str(proposal_id), "ask_price": ask_price,
                        "market": st.session_state.auto_market, "direction": contract_type,
                        "stake": requested_stake, "currency": currency,
                        "duration": int(st.session_state.auto_duration),
                        "signal_score": scan["score"], "candle": candle_key
                    }
                    st.warning(f"TRADE APPROVAL REQUIRED: {contract_type} on {st.session_state.auto_market} · Stake {requested_stake:.2f} {currency} · {int(st.session_state.auto_duration)} minute(s). No money has been used yet.")
                except Exception as exc:
                    st.error(f"Could not prepare Deriv proposal: {exc}")
                    st.session_state.auto_running = False
                    st.warning("Signal monitoring has stopped after the proposal error.")

            automatic_monitor()

        trade_log = st.session_state.get("auto_trades", [])
        if trade_log:
            st.markdown("#### Orders submitted during this app session")
            st.dataframe(pd.DataFrame(trade_log), use_container_width=True)
            st.caption("This log is held in Streamlit session memory. Export or persist it separately before relying on it as a permanent record.")

st.markdown("---")
st.caption("SMC KING · Deriv API market data and contract execution. Every purchase requires your individual approval; no signal guarantees profit.")
