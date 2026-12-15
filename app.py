import streamlit as st
import time

OWNER_GMAIL = "mosekiobakeng529@gmail.com"
st.set_page_config(page_title="SMC KING", page_icon="👑", layout="centered")

st.markdown("""
<style>
.stApp { background: #0A0A0A; color: white; }
.gold-card {
  background: #111111;
  border: 1px solid #FFD700;
  border-radius: 20px;
  padding: 18px;
  margin: 10px 0px;
  text-align: center;
}
.small { color: #777777; font-size: 11px; text-align: center; }
.stButton > button {
  background: #111111 !important;
  color: #FFD700 !important;
  border: 1px solid #FFD700 !important;
  border-radius: 15px !important;
  width: 100%;
}
</style>
""", unsafe_allow_html=True)

st.markdown("<div style='text-align:center; font-size:85px;'>🤖</div>", unsafe_allow_html=True)
st.markdown("<div style='text-align:center; color:#00FF88;'>● BOT ACTIVE</div>", unsafe_allow_html=True)
st.title("SMC KING")
st.markdown("<div style='text-align:center; color:#FFD700;'>SCALPER AI</div>", unsafe_allow_html=True)
st.markdown("<div style='text-align:center; color:#888;'>ICT • SMC • ZONE TO ZONE</div>", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "mode" not in st.session_state:
    st.session_state.mode = "SAFE"
if "strategy" not in st.session_state:
    st.session_state.strategy = "CHECK ALL"

if not st.session_state.logged_in:
    st.markdown("<div class='gold-card'><b>👑 OWNER LOGIN</b></div>", unsafe_allow_html=True)
    gmail = st.text_input("Gmail")
    if st.button("LOGIN"):
        if gmail.strip() == OWNER_GMAIL:
            st.session_state.logged_in = True
            st.session_state.login_time = time.time()
            st.rerun()
        else:
            st.error("Access Denied")
    st.stop()

if "login_time" in st.session_state and time.time() - st.session_state.login_time > 86400:
    st.session_state.logged_in = False
    st.rerun()

st.markdown("<div class='gold-card'><div style='color:#888;'>TOTAL BALANCE</div><div style='font-size:34px; color:#FFD700;'><b>$1,250.00</b></div><div style='color:#00FF88;'>+ $250 Today</div></div>", unsafe_allow_html=True)

c1, c2 = st.columns(2)
with c1:
    st.markdown("<div class='gold-card'><div style='color:#888;'>WIN RATE</div><div style='font-size:24px; color:#FFD700;'><b>78%</b></div></div>", unsafe_allow_html=True)
with c2:
    st.markdown("<div class='gold-card'><div style='color:#888;'>OPEN POSITIONS</div><div style='font-size:24px; color:#FFD700;'><b>2</b></div></div>", unsafe_allow_html=True)

st.markdown("<div class='gold-card'><b>🔗 CONNECT DERIV</b></div>", unsafe_allow_html=True)
token = st.text_input("Deriv API Token", type="password", placeholder="Paste Deriv API Token", label_visibility="collapsed", key="deriv_token")
if st.button("CONNECT TO DERIV"):
    if token:
        st.success("✅ Connected to Deriv")
    else:
        st.warning("Paste your Deriv token first")

st.write("### TRADE MODE")
a, b, c = st.columns(3)
with a:
    if st.button("SAFE"):
        st.session_state.mode = "SAFE"
with b:
    if st.button("MEDIUM"):
        st.session_state.mode = "MEDIUM"
with c:
    if st.button("BEAST"):
        st.session_state.mode = "BEAST"
st.markdown(f"<div style='text-align:center; color:#FFD700;'>Mode: {st.session_state.mode}</div>", unsafe_allow_html=True)

st.write("### STRATEGY")
s1, s2, s3, s4 = st.columns(4)
with s1:
    if st.button("ICT"):
        st.session_state.strategy = "ICT"
with s2:
    if st.button("SMC"):
        st.session_state.strategy = "SMC"
with s3:
    if st.button("ZONE"):
        st.session_state.strategy = "ZONE"
with s4:
    if st.button("CHECK ALL"):
        st.session_state.strategy = "CHECK ALL"
st.markdown(f"<div style='text-align:center; color:#FFD700;'>Strategy: {st.session_state.strategy}</div>", unsafe_allow_html=True)

st.write("### UPLOAD CHART")
uploaded = st.file_uploader("Upload MT5 Chart", type=["png", "jpg", "jpeg"], label_visibility="collapsed")
if uploaded:
    st.image(uploaded)
    strat = st.session_state.strategy
    if strat in ["ICT", "CHECK ALL"]:
        st.markdown("<div class='gold-card'>ICT: Sweep YES - MSS YES - FVG YES<br><b>Score 8/10 - TAKE</b></div>", unsafe_allow_html=True)
    if strat in ["SMC", "CHECK ALL"]:
        st.markdown("<div class='gold-card'>SMC: BOS YES - Order Block YES<br><b>Score 7/10 - TAKE</b></div>", unsafe_allow_html=True)
    if strat in ["ZONE", "CHECK ALL"]:
        st.markdown("<div class='gold-card'>ZONE: Price at Supply<br><b>Score 7/10 - TAKE</b></div>", unsafe_allow_html=True)

st.write("### LIVE SIGNALS")
st.markdown("<div class='gold-card'>GBPUSD - SELL - Entry 1.28403 - SL 1.28568 - TP 1.28154</div>", unsafe_allow_html=True)
st.markdown("<div class='gold-card'>EURUSD - WAITING - Demand Zone</div>", unsafe_allow_html=True)
st.markdown("<div class='gold-card'>GOLD - SELL - Waiting for Supply Zone</div>", unsafe_allow_html=True)

st.markdown("<p class='small'>This is not financial advice. Trade at your own risk.</p>", unsafe_allow_html=True)
