
import streamlit as st
import time
import hmac

st.set_page_config(
    page_title="SMC KING | Institutional",
    page_icon="♛",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -----------------------------
# CONFIGURATION
# -----------------------------
OWNER_GMAIL = st.secrets.get("OWNER_GMAIL", "")
OWNER_PASSWORD = st.secrets.get("OWNER_PASSWORD", "")

# -----------------------------
# SESSION
# -----------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "login_time" not in st.session_state:
    st.session_state.login_time = 0

if "mode" not in st.session_state:
    st.session_state.mode = "SAFE"

if "strategy" not in st.session_state:
    st.session_state.strategy = "CHECK ALL"

if "page" not in st.session_state:
    st.session_state.page = "OVERVIEW"

# -----------------------------
# PREMIUM ANIMATED DESIGN
# -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Orbitron:wght@500;600;700&display=swap');

:root {
    --gold: #D8B15A;
    --gold-light: #F5D98A;
    --bg: #080A0D;
    --panel: rgba(19,22,27,0.88);
    --muted: #858B94;
}

.stApp {
    background: var(--bg);
    color: #F5F5F5;
    font-family: 'DM Sans', sans-serif;
}

/* Animated premium background */
.stApp::before {
    content: "";
    position: fixed;
    inset: -50%;
    z-index: 0;
    pointer-events: none;
    background:
        radial-gradient(ellipse at 20% 30%, rgba(190,140,40,.15), transparent 35%),
        radial-gradient(ellipse at 80% 65%, rgba(120,85,25,.13), transparent 38%),
        radial-gradient(ellipse at 50% 100%, rgba(210,170,80,.08), transparent 35%);
    animation: goldflow 14s ease-in-out infinite alternate;
}

.stApp::after {
    content: "";
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    opacity: .12;
    background-image:
        linear-gradient(rgba(216,177,90,.10) 1px, transparent 1px),
        linear-gradient(90deg, rgba(216,177,90,.10) 1px, transparent 1px);
    background-size: 55px 55px;
    mask-image: linear-gradient(to bottom, black, transparent 85%);
}

@keyframes goldflow {
    from { transform: translate(-2%, -1%) rotate(0deg); }
    to { transform: translate(2%, 2%) rotate(7deg); }
}

.block-container {
    position: relative;
    z-index: 1;
    max-width: 1050px;
    padding: 1.2rem 1rem 4rem;
}

header, footer, #MainMenu {
    visibility: hidden;
}

/* Header */
.brand {
    font-family: 'Orbitron', sans-serif;
    color: var(--gold-light);
    font-size: 27px;
    font-weight: 700;
    letter-spacing: 3px;
}

.subbrand {
    color: var(--muted);
    font-size: 10px;
    letter-spacing: 4px;
}

.status {
    color: #E7C879;
    font-size: 10px;
    letter-spacing: 2px;
    border: 1px solid rgba(216,177,90,.3);
    border-radius: 30px;
    padding: 7px 12px;
    display: inline-block;
}

.panel {
    background: linear-gradient(145deg, rgba(25,28,33,.96), rgba(12,14,18,.94));
    border: 1px solid rgba(216,177,90,.20);
    border-radius: 17px;
    padding: 18px;
    margin: 9px 0;
    box-shadow: 0 10px 35px rgba(0,0,0,.2);
}

.panel-label {
    color: #8D929A;
    font-size: 10px;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.panel-value {
    color: var(--gold-light);
    font-size: 25px;
    font-weight: 700;
    margin-top: 8px;
}

.panel-note {
    color: #9299A2;
    font-size: 11px;
    margin-top: 5px;
}

.section-title {
    color: #F1D58E;
    font-family: 'Orbitron', sans-serif;
    font-size: 13px;
    letter-spacing: 2px;
    margin: 23px 0 10px;
}

.gold-line {
    height: 1px;
    background: linear-gradient(90deg, transparent, #B99448, transparent);
    margin: 15px 0;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #D9B45F, #A77D31) !important;
    color: #111 !important;
    border: none !important;
    border-radius: 11px !important;
    min-height: 43px;
    font-weight: 700 !important;
    letter-spacing: 1px;
}

.stButton > button:hover {
    box-shadow: 0 0 20px rgba(216,177,90,.25);
    transform: translateY(-1px);
}

div[data-baseweb="tab-list"] {
    gap: 7px;
}

.stTextInput input, .stSelectbox div[data-baseweb="select"] {
    background: #14171C !important;
    border-color: rgba(216,177,90,.25) !important;
    color: white !important;
}

.stRadio label, .stSelectbox label {
    color: #D8D8D8 !important;
}

.small-print {
    color: #666D76;
    text-align: center;
    font-size: 10px;
    margin-top: 25px;
}

@media (max-width: 600px) {
    .block-container {
        padding: .8rem .7rem 3rem;
    }
    .brand { font-size: 22px; }
    .panel { padding: 14px; }
    .panel-value { font-size: 21px; }
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# LOGIN
# -----------------------------
if OWNER_GMAIL and OWNER_PASSWORD:
    if st.session_state.logged_in and time.time() - st.session_state.login_time > 86400:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        st.markdown("""
        <div style="text-align:center; padding:35px 0 20px">
            <div class="brand">SMC KING</div>
            <div class="subbrand">INSTITUTIONAL TRADING SYSTEM</div>
            <div class="gold-line"></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">OWNER AUTHENTICATION</div>', unsafe_allow_html=True)
        email = st.text_input("Owner email")
        password = st.text_input("Password", type="password")

        if st.button("ACCESS TERMINAL", use_container_width=True):
            valid_email = hmac.compare_digest(email.strip().lower(), OWNER_GMAIL.strip().lower())
            valid_password = hmac.compare_digest(password, OWNER_PASSWORD)

            if valid_email and valid_password:
                st.session_state.logged_in = True
                st.session_state.login_time = time.time()
                st.rerun()
            else:
                st.error("Authentication failed.")

        st.stop()
else:
    st.warning("PREVIEW MODE — Configure owner credentials before publishing this app.")

# -----------------------------
# HEADER
# -----------------------------
left, right = st.columns([3, 1])

with left:
    st.markdown("""
    <div class="brand">SMC KING</div>
    <div class="subbrand">INSTITUTIONAL SCALPING TERMINAL</div>
    """, unsafe_allow_html=True)

with right:
    st.markdown('<div class="status">● SYSTEM ONLINE</div>', unsafe_allow_html=True)

st.markdown('<div class="gold-line"></div>', unsafe_allow_html=True)

# -----------------------------
# NAVIGATION
# -----------------------------
pages = ["OVERVIEW", "MARKETS", "AI ANALYSIS", "TRADING", "SETTINGS"]

st.session_state.page = st.radio(
    "Navigation",
    pages,
    index=pages.index(st.session_state.page),
    horizontal=True,
    label_visibility="collapsed"
)

st.markdown('<div class="gold-line"></div>', unsafe_allow_html=True)

# -----------------------------
# OVERVIEW
# -----------------------------
if st.session_state.page == "OVERVIEW":

    st.markdown('<div class="section-title">ACCOUNT OVERVIEW</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
        <div class="panel-label">DERIV MT5 ACCOUNT BALANCE</div>
        <div class="panel-value">NOT CONNECTED</div>
        <div class="panel-note">Waiting for verified MT5 account data</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("""
        <div class="panel">
            <div class="panel-label">WIN RATE</div>
            <div class="panel-value">--</div>
            <div class="panel-note">Awaiting trade history</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="panel">
            <div class="panel-label">OPEN POSITIONS</div>
            <div class="panel-value">--</div>
            <div class="panel-note">Awaiting MT5 connection</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">SYSTEM STATUS</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
        <div class="panel-label">MT5 EXECUTION BRIDGE</div>
        <div class="panel-value" style="font-size:17px">NOT CONNECTED</div>
        <div class="panel-note">A running MT5 terminal or compatible VPS is required.</div>
    </div>
    """, unsafe_allow_html=True)

# -----------------------------
# MARKETS
# -----------------------------
elif st.session_state.page == "MARKETS":

    st.markdown('<div class="section-title">MARKET WATCH</div>', unsafe_allow_html=True)

    for symbol in ["EURUSD", "GBPUSD", "XAUUSD"]:
        st.markdown(f"""
        <div class="panel">
            <div class="panel-label">{symbol}</div>
            <div class="panel-value" style="font-size:17px">WAITING FOR LIVE DATA</div>
            <div class="panel-note">Price feed not connected</div>
        </div>
        """, unsafe_allow_html=True)

# -----------------------------
# AI ANALYSIS
# -----------------------------
elif st.session_state.page == "AI ANALYSIS":

    st.markdown('<div class="section-title">SMART MONEY ANALYSIS</div>', unsafe_allow_html=True)

    st.selectbox(
        "Trading strategy",
        ["CHECK ALL", "ICT", "SMC", "ZONE"],
        key="strategy"
    )

    uploaded = st.file_uploader(
        "Upload MT5 chart",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded:
        st.image(uploaded, use_container_width=True)

        st.markdown("""
        <div class="panel">
            <div class="panel-label">CHART STATUS</div>
            <div class="panel-value" style="font-size:17px">IMAGE RECEIVED</div>
            <div class="panel-note">
                Image preview only. Automated chart analysis has not yet been connected.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
        <div class="panel-label">ANALYSIS MODULES</div>
        <div class="panel-note">Liquidity sweep · BOS · CHoCH · Order Block · FVG · Retest</div>
        <div class="panel-value" style="font-size:16px">AWAITING ANALYSIS ENGINE</div>
    </div>
    """, unsafe_allow_html=True)

# -----------------------------
# TRADING
# -----------------------------
elif st.session_state.page == "TRADING":

    st.markdown('<div class="section-title">TRADE CONTROL</div>', unsafe_allow_html=True)

    st.selectbox(
        "Trading mode",
        ["SAFE", "MEDIUM", "BEAST"],
        key="mode"
    )

    risk = st.slider("Risk per trade (%)", 0.1, 2.0, 1.0, 0.1)

    st.markdown(f"""
    <div class="panel">
        <div class="panel-label">SELECTED RISK</div>
        <div class="panel-value">{risk:.1f}%</div>
        <div class="panel-note">Risk setting only. No orders will be placed.</div>
    </div>
    """, unsafe_allow_html=True)

    st.warning("Live execution is disabled until the MT5 bridge and risk controls are tested.")

# -----------------------------
# SETTINGS
# -----------------------------
elif st.session_state.page == "SETTINGS":

    st.markdown('<div class="section-title">SYSTEM SETTINGS</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
        <div class="panel-label">BROKER</div>
        <div class="panel-value" style="font-size:18px">DERIV MT5</div>
        <div class="panel-note">MT5 integration pending</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
        <div class="panel-label">SECURITY</div>
        <div class="panel-note">Never paste your Deriv password or API token into public code.</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("LOG OUT", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("""
<div class="small-print">
    SMC KING · INSTITUTIONAL EDITION<br>
    Market data and trading execution are not connected yet.<br>
    Trading involves risk. This is not financial advice.
</div>
""", unsafe_allow_html=True)
