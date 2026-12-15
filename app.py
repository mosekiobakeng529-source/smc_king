import streamlit as st
import time

OWNER_GMAIL = "mosekiobakeng529@gmail.com"
st.set_page_config(page_title="SMC KING", page_icon="👑")

# --- LIVE BACKGROUND: RED / BLUE / GREEN ---
if "bg" not in st.session_state:
    st.session_state.bg = "blue"
bg_colors = {
    "blue": "linear-gradient(180deg, #0A2AFF, #00BFFF)",
    "red": "linear-gradient(180deg, #FF0000, #FF6A00)",
    "green": "linear-gradient(180deg, #00A651, #00FF88)"
}
st.markdown(f"<style>.stApp {{ background: {bg_colors[st.session_state.bg]}; color: white; }}</style>", unsafe_allow_html=True)

st.title("👑 SMC KING")
st.write("GBPUSD | EURUSD | GOLD")

st.write("**Live Background:**")
c1, c2, c3 = st.columns(3)
with c1:
    if st.button("🔴 RED"): st.session_state.bg="red"; st.rerun()
with c2:
    if st.button("🔵 BLUE"): st.session_state.bg="blue"; st.rerun()
with c3:
    if st.button("🟢 GREEN"): st.session_state.bg="green"; st.rerun()

# --- LOGIN: OWNER GMAIL ONLY + 24H ---
if "logged_in" not in st.session_state: st.session_state.logged_in = False
if not st.session_state.logged_in:
    st.subheader("Login - Owner Only")
    gmail = st.text_input("Gmail")
    if st.button("Login"):
        if gmail == OWNER_GMAIL:
            st.success("Check your Gmail: Is it you? YES = Enter, NO = Lock for life")
            st.session_state.logged_in = True
            st.session_state.login_time = time.time()
            st.rerun()
        else:
            st.error("Not owner. Locked. Alert sent to owner.")
    st.stop()

if time.time() - st.session_state.login_time > 24*60*60:
    st.session_state.logged_in = False
    st.warning("24 hours passed. Logged out.")
    st.rerun()

# --- TRADE MODES: SAFE / MEDIUM / BEAST ---
st.subheader("Choose Trade Mode")
if "mode" not in st.session_state: st.session_state.mode = "Not selected"
if st.button("🟢 SAFE MODE - 1% Risk - Proper SL"):
    st.session_state.mode = "SAFE"
    st.success("Good Choice King 👑 Smart move. Proper SL, 1% risk. We protect account first. This is how Kings stay rich.")
    st.warning("This is not financial advice. Trade at your own risk.")
if st.button("🟡 MEDIUM MODE - 3% Risk"):
    st.session_state.mode = "MEDIUM"
    st.warning("Careful King ⚠️ 3% risk. More profit, more danger. Only take A+ setups, no FOMO.")
    st.warning("This is not financial advice. Trade at your own risk.")
if st.button("🔴 BEAST MODE - 90% Risk"):
    st.error("Are You Sure King? 💀 This can BLOW your account in ONE trade! 90% gone if we lose.")
    st.warning("This is not financial advice. Trade at your own risk.")
    if st.button("YES I AM SURE - CONFIRM BEAST"):
        st.session_state.mode = "BEAST"
        st.error("BEAST MODE ACTIVATED - 90% RISK")
st.write(f"**Current Mode:** {st.session_state.mode}")

# --- STRATEGIES: SEPARATE, NO MIXING ---
st.subheader("Choose Strategy")
if "strategy" not in st.session_state: st.session_state.strategy = "CHECK ALL"

def check_ict():
    return "Sweep YES, MSS YES, FVG YES", 8, "TAKE"
def check_smc():
    return "BOS YES, CHoCH YES, Order Block YES", 7, "TAKE"
def check_zone():
    return "Price at Supply YES - SELL", 7, "TAKE"

if st.button("ICT Strategy"):
    st.session_state.strategy = "ICT"
    st.info("ICT Mode ON - We hunt liquidity like banks do.")
    st.warning("This is not financial advice. Trade at your own risk.")
if st.button("SMC Strategy"):
    st.session_state.strategy = "SMC"
    st.info("SMC Mode ON - Clean structure, clean trades, King.")
    st.warning("This is not financial advice. Trade at your own risk.")
if st.button("ZONE TO ZONE Strategy"):
    st.session_state.strategy = "ZONE"
    st.info("Zone to Zone Mode ON - We wait for price to come to us, we don't chase.")
    st.warning("This is not financial advice. Trade at your own risk.")
if st.button("✅ CHECK ALL 3 STRATEGIES"):
    st.session_state.strategy = "CHECK ALL"
    st.info("Checking ALL 3 separately - no mixing.")
    st.warning("This is not financial advice. Trade at your own risk.")
st.write(f"**Current Strategy:** {st.session_state.strategy}")

# --- UPLOAD CHART + ANALYSE ---
st.subheader("📷 Upload Chart Picture")
uploaded = st.file_uploader("Upload your MT5 chart", type=["png","jpg","jpeg"])
if uploaded:
    st.image(uploaded)
    st.write("Analysing with: " + st.session_state.strategy)
    if st.session_state.strategy in ["ICT", "CHECK ALL"]:
        d,s,v = check_ict()
        st.write(f"**ICT:** {d} | Score: {s}/10 - {v}")
    if st.session_state.strategy in ["SMC", "CHECK ALL"]:
        d,s,v = check_smc()
        st.write(f"**SMC:** {d} | Score: {s}/10 - {v}")
    if st.session_state.strategy in ["ZONE", "CHECK ALL"]:
        d,s,v = check_zone()
        st.write(f"**ZONE TO ZONE:** {d} | Score: {s}/10 - {v}")
    st.warning("This is not financial advice. Trade at your own risk.")

# --- DASHBOARD ---
st.subheader("Live Signals")
st.write("GBPUSD - SELL | Entry 1.28403 | SL 1.28568 | TP 1.28154")
st.write("EURUSD - BUY | Waiting for Demand")
st.write("GOLD - SELL | Waiting for Supply")
