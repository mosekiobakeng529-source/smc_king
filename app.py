import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timezone
from io import BytesIO
import json
import time
import requests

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
    "deriv_token": "", "deriv_app_id": "", "deriv_account_id": "", "deriv_balance": None,
    "deriv_symbols": [], "auto_running": False, "auto_trades": [], "auto_last_candle": None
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

# ---------- Current Deriv Options API helpers ----------
def deriv_request(app_id, payload, token=None, account_id=None, timeout=15):
    """Send one request through Deriv's current Options WebSocket API.

    Public market-data requests use the public WebSocket. Account-scoped
    requests obtain a fresh, single-use OTP over REST and connect to the
    account-specific demo/real WebSocket URL returned by Deriv.
    """
    try:
        import websocket
    except ImportError as exc:
        raise RuntimeError("websocket-client is missing. Install requirements.txt again.") from exc

    if token:
        if not app_id or not str(app_id).strip().isdigit():
            raise RuntimeError("A valid Deriv App ID is required for Personal Access Token authentication.")
        if not account_id:
            raise RuntimeError("Enter the Deriv account ID linked to this Personal Access Token.")
        headers = {
            "Authorization": f"Bearer {token}",
            "Deriv-App-ID": str(app_id).strip(),
            "Content-Type": "application/json",
        }
        otp_url = f"https://api.derivws.com/trading/v1/options/accounts/{str(account_id).strip()}/otp"
        try:
            otp_response = requests.post(otp_url, headers=headers, timeout=timeout)
        except requests.RequestException as exc:
            raise RuntimeError(f"Could not request a secure Deriv connection: {exc}") from exc
        try:
            otp_data = otp_response.json()
        except ValueError:
            raise RuntimeError(f"Deriv OTP service returned an unreadable response (HTTP {otp_response.status_code}).")
        if not otp_response.ok:
            errors = otp_data.get("errors") or []
            detail = errors[0].get("message") if errors else otp_data.get("message")
            raise RuntimeError(detail or f"Deriv authentication failed (HTTP {otp_response.status_code}).")
        ws_url = (otp_data.get("data") or {}).get("url")
        if not ws_url or not ws_url.startswith("wss://api.derivws.com/trading/v1/options/ws/"):
            raise RuntimeError("Deriv did not return a valid account WebSocket URL. No request was sent.")
    else:
        ws_url = "wss://api.derivws.com/trading/v1/options/ws/public"

    ws = None
    try:
        ws = websocket.create_connection(ws_url, timeout=timeout, enable_multithread=False)
        ws.send(json.dumps(payload))
        raw = ws.recv()
        response = json.loads(raw)
        if response.get("error"):
            error = response["error"]
            code = error.get("code", "DerivError")
            message = error.get("message", "Deriv request failed")
            raise RuntimeError(f"{code}: {message}")
        return response
    except (ValueError, websocket.WebSocketException, OSError) as exc:
        raise RuntimeError(f"Deriv WebSocket request failed: {exc}") from exc
    finally:
        if ws is not None:
            try:
                ws.close()
            except Exception:
                pass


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
    live_connected = bool(st.session_state.get("deriv_token") and st.session_state.get("deriv_app_id") and st.session_state.get("deriv_account_id"))
    mode_label = "DERIV CONNECTED" if live_connected else "ANALYSIS ONLY"
    mode_note = "Account session present" if live_connected else "Connect Deriv to load live data"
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
        st.markdown(f'<div class="panel"><div class="metric-label">DATA STATUS</div><div class="metric-value" style="font-size:17px">UPLOAD</div></div>', unsafe_allow_html=True)
    st.info("Use AUTO DESK to load Deriv markets, select the exact market yourself, inspect live candles and optionally arm the SMC execution engine. Trading is OFF until you explicitly start it.")
    st.markdown("#### Start an analysis")
    st.write("Open **AUTO DESK** to choose a live Deriv market, or use **SMC ANALYSIS** to inspect historical OHLC files.")

# ---------- Deriv live account and market data ----------
with tabs[1]:
    st.markdown("### Deriv live connection")
    st.write("Uses Deriv's current REST + OTP + WebSocket connection. Your Personal Access Token is entered only in this password field and is not written into the source code.")
    with st.form("deriv_connect_form"):
        app_id = st.text_input("Deriv App ID", value="", placeholder="Your Deriv application ID")
        account_id = st.text_input("Deriv account ID", value="", placeholder="Example format: CR... or VRTC... / account shown in Deriv")
        api_token = st.text_input("Deriv Personal Access Token", type="password", placeholder="Paste your PAT here — never send it in chat")
        connect = st.form_submit_button("CONNECT & VERIFY ACCOUNT", use_container_width=True)
    if connect:
        if not app_id.strip().isdigit() or not account_id.strip() or not api_token.strip():
            st.error("Enter the App ID, account ID and Personal Access Token.")
        else:
            with st.spinner("Requesting a secure account connection from Deriv..."):
                try:
                    response = deriv_request(app_id.strip(), {"balance": 1, "subscribe": 0},
                                             api_token.strip(), account_id.strip())
                    bal = response.get("balance", {})
                    if "balance" not in bal or not bal.get("currency"):
                        raise RuntimeError("Deriv connected but did not return a verified account balance and currency.")
                    st.session_state.deriv_app_id = app_id.strip()
                    st.session_state.deriv_account_id = account_id.strip()
                    st.session_state.deriv_token = api_token.strip()
                    st.session_state.deriv_balance = bal
                    st.success("Deriv confirmed the account connection and returned its balance.")
                except Exception as exc:
                    st.session_state.deriv_token = ""
                    st.session_state.deriv_balance = None
                    st.error(f"Connection not verified: {exc}")
    if st.session_state.get("deriv_balance") and st.session_state.get("deriv_token"):
        bal = st.session_state.deriv_balance
        st.markdown(f'<div class="panel"><div class="metric-label">VERIFIED DERIV ACCOUNT BALANCE</div><div class="metric-value">{money(bal.get("balance"), bal.get("currency", ""))}</div><div class="muted">Account: {bal.get("loginid", st.session_state.deriv_account_id)} · Returned by Deriv</div></div>', unsafe_allow_html=True)
        if st.button("REFRESH ACCOUNT BALANCE", use_container_width=True):
            try:
                response = deriv_request(st.session_state.deriv_app_id, {"balance": 1, "subscribe": 0},
                                         st.session_state.deriv_token, st.session_state.deriv_account_id)
                st.session_state.deriv_balance = response.get("balance", {})
                st.rerun()
            except Exception as exc:
                st.error(f"Balance refresh failed: {exc}")
        st.caption("The connection and balance have been verified. A trade permission is only confirmed if Deriv accepts a trade-authorised request; no trade is placed by this connection check.")
    else:
        st.info("Not connected. The dashboard will not display a made-up balance or claim that the account is connected.")
    st.markdown("#### Live market quote")
    quote_symbol = st.text_input("Deriv market symbol", value="1HZ100V", help="Load the official market list in AUTO DESK to choose a valid symbol.")
    if st.button("GET LIVE QUOTE", use_container_width=True):
        try:
            tick = deriv_request(None, {"ticks": quote_symbol.strip(), "subscribe": 0})
            q = tick.get("tick", {})
            if q.get("quote") is None:
                raise RuntimeError("Deriv did not return a quote for that symbol.")
            st.markdown(f'<div class="panel"><div class="metric-label">DERIV LIVE QUOTE · {quote_symbol}</div><div class="metric-value">{float(q.get("quote")):,.5f}</div><div class="muted">Epoch: {q.get("epoch", "n/a")} · Public Deriv market feed</div></div>', unsafe_allow_html=True)
        except Exception as exc:
            st.error(f"Quote request failed: {exc}")

# ---------- SMC Analysis ----------
with tabs[2]:
    st.markdown("### Market structure analysis")
    st.caption("Start with EURUSD · M5. The selected symbol/timeframe are labels for your uploaded file; the CSV itself supplies the candles.")
    c1,c2,c3 = st.columns(3)
    with c1:
        symbol = st.selectbox("Symbol", ["EURUSD","GBPUSD","XAUUSD (GOLD)","OTHER"])
    with c2:
        timeframe = st.selectbox("Timeframe", ["M5","M1","M15","M30","H1","H4"])
    with c3:
        profile = st.selectbox("Analysis profile", ["SAFE","MEDIUM","AGGRESSIVE"])
    uploaded = st.file_uploader("Upload OHLC CSV exported from MT5", type=["csv"], key="ohlc_upload",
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
                    f'<div class="panel"><div style="font-size:17px;font-weight:800;color:#ffe1a0">{name}</div>'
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
    st.caption("A planning and risk-check screen. It does not send orders to Deriv or MetaTrader.")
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
        st.write("**Market data:** Historical SMC analysis uses uploaded OHLC files until Deriv is connected.")
    if st.button("LOG OUT",use_container_width=True):
        st.session_state.logged_in=False
        st.session_state.login_time=None
        st.rerun()

# ---------- Deriv Auto Desk: live market selection + SMC-triggered contracts ----------
with tabs[7]:
    st.markdown("### AUTO DESK")
    st.markdown('<div class="king-sub">SELECT YOUR MARKET · REVIEW THE SIGNAL · CONTROL EXECUTION</div>', unsafe_allow_html=True)
    st.warning("Deriv options are not MT5 forex/CFD positions. CALL/PUT contracts have a fixed stake and expiry; the stake is at risk. Auto trading is OFF by default.")

    connected = bool(st.session_state.get("deriv_token") and st.session_state.get("deriv_app_id") and st.session_state.get("deriv_account_id"))
    if not connected:
        st.error("Connect your Deriv account first in the DERIV LIVE tab. For real order execution, your API token needs trade permission as well as read permission.")
    else:
        st.success("Deriv account session found. Confirm the account and token permissions before enabling execution.")

    m1, m2 = st.columns([1, 1])
    with m1:
        if st.button("LOAD AVAILABLE DERIV MARKETS", use_container_width=True):
            try:
                raw_symbols = deriv_request(None, {"active_symbols":"brief", "contract_type":["CALL", "PUT"]})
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
        chosen_label = st.selectbox("YOU CHOOSE THE MARKET", labels, key="auto_market_choice")
        chosen = next(x for x in symbols if x["label"] == chosen_label)
        c1, c2, c3 = st.columns(3)
        with c1:
            candle_minutes = st.selectbox("Analysis timeframe", [1, 5, 15, 30, 60], index=1, format_func=lambda x:f"M{x}")
        with c2:
            trade_mode = st.selectbox("Trading mode", ["Normal", "Aggressive", "Precision"])
        with c3:
            contract_minutes = st.selectbox("Contract duration", [1, 2, 3, 5, 10, 15], index=4, format_func=lambda x:f"{x} minute(s)")
        c4, c5 = st.columns(2)
        with c4:
            stake = st.number_input("Stake per contract (account currency)", min_value=0.35, max_value=10.0, value=1.0, step=0.5)
        with c5:
            max_trades = st.number_input("Maximum trades this session", min_value=1, max_value=20, value=3, step=1)

        st.markdown(f'<div class="panel"><div class="metric-label">SELECTED MARKET</div><div class="metric-value" style="font-size:24px">{chosen["name"]}</div><div class="muted">Deriv symbol: {chosen["symbol"]} · M{candle_minutes} analysis · {contract_minutes}-minute CALL/PUT contract</div></div>', unsafe_allow_html=True)

        if st.button("FETCH LIVE CANDLES & ANALYSE", use_container_width=True):
            try:
                hist = deriv_request(None, {
                    "ticks_history":chosen["symbol"], "count":160, "end":"latest",
                    "style":"candles", "granularity":int(candle_minutes)*60
                })
                candles = hist.get("candles", [])
                if len(candles) < 35:
                    st.error(f"Deriv returned only {len(candles)} candles. At least 35 are needed for this SMC scan.")
                else:
                    live_df = pd.DataFrame(candles)
                    live_df = live_df.rename(columns={"epoch":"time"})
                    live_df["time"] = pd.to_datetime(live_df["time"], unit="s", utc=True)
                    for col in ["open","high","low","close"]:
                        live_df[col] = pd.to_numeric(live_df[col], errors="coerce")
                    live_df = live_df.dropna(subset=["open","high","low","close"]).reset_index(drop=True)
                    # Exclude the newest possibly-forming candle; analyse only closed candles.
                    closed_df = live_df.iloc[:-1].copy().reset_index(drop=True)
                    result = analyse_smc(closed_df)
                    st.session_state.auto_live_df = closed_df
                    st.session_state.auto_live_result = result
                    st.session_state.auto_live_symbol = chosen["symbol"]
                    st.session_state.auto_live_candle = str(closed_df.time.iloc[-1])
                    st.success(f"Analysed {len(closed_df)} closed Deriv candles. Latest candle: {st.session_state.auto_live_candle}")
            except Exception as exc:
                st.error(f"Live candle request failed: {exc}")

        if st.session_state.get("auto_live_result") is not None and st.session_state.get("auto_live_symbol") == chosen["symbol"]:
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
        st.caption("Normal requires a stronger checklist. Aggressive accepts a lower score. Precision requires the strongest score. Every order is a Deriv CALL or PUT contract, not an MT5 position.")
        mode_threshold = {"Normal":4, "Aggressive":3, "Precision":5}[trade_mode]
        st.write(f"Current minimum SMC checklist: **{mode_threshold}/5**, plus a confirmed directional BOS.")
        st.info(f"Your selected settings allow up to {int(max_trades)} contracts. Maximum possible stake loss if all lose: {money(float(stake) * int(max_trades), st.session_state.deriv_balance.get('currency', '') if st.session_state.get('deriv_balance') else '')}.")
        st.checkbox("I understand that each contract can lose its full stake and I approve this selected market, stake, duration and trade limit", key="auto_loss_ack")
        if st.button("START AUTO TRADING ON MY SELECTED MARKET", type="primary", use_container_width=True,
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
            st.success("Auto trading armed for the market you selected. It will only submit an order when a qualifying closed-candle SMC signal appears.")

        if st.session_state.get("auto_running") and st.session_state.get("auto_market") == chosen["symbol"]:
            st.markdown('<div class="panel"><div class="metric-label">EXECUTION STATUS</div><div class="metric-value" style="font-size:22px;color:#9fe3bd">AUTO MODE ARMED</div><div class="muted">Selected market only · Stops at your session trade limit or when you press STOP</div></div>', unsafe_allow_html=True)
            # Streamlit fragment refreshes the market scan while this page remains open.
            @st.fragment(run_every="20s")
            def automatic_monitor():
                if not st.session_state.get("auto_running"):
                    st.info("Auto trading is stopped.")
                    return
                history = deriv_request(None, {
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
                contract_type = "CALL" if scan["bias"] == "BULLISH" else "PUT"
                try:
                    bal = deriv_request(st.session_state.deriv_app_id, {"balance":1,"subscribe":0}, st.session_state.deriv_token, st.session_state.deriv_account_id).get("balance", {})
                    currency = bal.get("currency")
                    available_balance = float(bal.get("balance", 0) or 0)
                    requested_stake = float(st.session_state.auto_stake)
                    if not currency:
                        raise RuntimeError("Deriv did not return the account currency; order blocked.")
                    if requested_stake > available_balance:
                        raise RuntimeError(
                            f"Stake {requested_stake:.2f} {currency} is greater than the available balance "
                            f"{available_balance:.2f} {currency}. No order was sent."
                        )
                    proposal = deriv_request(None, {
                        "proposal":1, "amount":float(st.session_state.auto_stake), "basis":"stake",
                        "contract_type":contract_type, "currency":currency,
                        "duration":int(st.session_state.auto_duration), "duration_unit":"m",
                        "underlying_symbol":st.session_state.auto_market
                    })
                    offer = proposal.get("proposal", {})
                    proposal_id = offer.get("id")
                    ask_price = float(offer.get("ask_price", 0))
                    if not proposal_id or ask_price <= 0:
                        raise RuntimeError("Deriv did not return a valid contract proposal. No order was sent.")
                    bought = deriv_request(st.session_state.deriv_app_id, {
                        "buy":str(proposal_id), "price":ask_price
                    }, st.session_state.deriv_token, st.session_state.deriv_account_id)
                    contract = bought.get("buy", {})
                    trades.append({
                        "time":datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                        "market":st.session_state.auto_market, "direction":contract_type,
                        "stake":st.session_state.auto_stake, "contract_id":contract.get("contract_id"),
                        "buy_price":contract.get("buy_price"), "status":"BOUGHT",
                        "signal_score":scan["score"], "candle":candle_key
                    })
                    st.session_state.auto_trades = trades
                    st.success(f"Deriv confirmed contract purchase. Contract ID: {contract.get('contract_id','returned by Deriv')}")
                except Exception as exc:
                    st.error(f"Order was not confirmed by Deriv: {exc}")
                    st.session_state.auto_running = False
                    st.warning("Auto trading has been stopped after the execution error. Check the Deriv account and API permissions.")
            automatic_monitor()

        trade_log = st.session_state.get("auto_trades", [])
        if trade_log:
            st.markdown("#### Orders submitted during this app session")
            st.dataframe(pd.DataFrame(trade_log), use_container_width=True)
            st.caption("This log is held in Streamlit session memory. Export or persist it separately before relying on it as a permanent record.")

st.markdown("---")
st.caption("SMC KING · Deriv API market data and contract execution. Auto execution only runs after explicit activation; no signal guarantees profit.")
