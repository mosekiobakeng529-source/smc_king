
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime

# ============================================================
# SMC KING - SCALPER AI
# Android-first Streamlit application
# Historical OHLC analysis; no fake live connections.
# ============================================================

OWNER_GMAIL = "mosekiobakeng529@gmail.com"

st.set_page_config(
    page_title="SMC KING | Scalper AI",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- PREMIUM DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
:root {
 --gold:#d6b46a;
 --gold2:#f1d99b;
 --ink:#080a0d;
}
html, body, [class*="css"] {
 font-family:'Manrope',sans-serif;
}
.stApp {
 color:#f2f3f5;
 background:
 radial-gradient(ellipse at 12% 8%,rgba(214,180,106,.12),transparent 34%),
 radial-gradient(ellipse at 88% 22%,rgba(67,105,139,.10),transparent 30%),
 linear-gradient(135deg,#07090c,#10141a,#080a0d);
}
.stApp:before {
 content:"";
 position:fixed;
 inset:-40%;
 pointer-events:none;
 z-index:0;
 background:repeating-linear-gradient(
 115deg,transparent 0 90px,
 rgba(214,180,106,.025) 91px 93px,
 transparent 94px 180px);
 animation:drift 24s linear infinite;
}
@keyframes drift {
 from {transform:translate3d(-2%,0,0) rotate(0deg);}
 to {transform:translate3d(2%,0,0) rotate(3deg);}
}
.block-container {
 max-width:1250px;
 padding-top:1.1rem;
 padding-bottom:3rem;
 position:relative;
 z-index:1;
}
.king-brand {
 color:var(--gold2);
 font-size:12px;
 letter-spacing:.28em;
 font-weight:800;
}
.king-title {
 font-size:clamp(30px,6vw,54px);
 line-height:1;
 font-weight:800;
 letter-spacing:-.06em;
 margin:.25rem 0;
}
.king-sub {
 color:#9ba3ad;
 letter-spacing:.18em;
 font-size:10px;
}
.panel {
 background:linear-gradient(145deg,rgba(23,28,36,.96),rgba(12,15,20,.96));
 border:1px solid rgba(214,180,106,.25);
 border-radius:18px;
 padding:17px;
 box-shadow:0 12px 36px rgba(0,0,0,.22);
 margin-bottom:12px;
}
.metric-label {
 color:#929ba7;
 font-size:10px;
 letter-spacing:.16em;
 text-transform:uppercase;
}
.metric-value {
 color:#f3d99a;
 font-size:27px;
 font-weight:800;
 margin-top:4px;
}
.muted {
 color:#929ba7;
 font-size:12px;
}
div.stButton>button,
div.stDownloadButton>button {
 border:1px solid rgba(214,180,106,.65);
 border-radius:11px;
 background:linear-gradient(135deg,#d7b76f,#a98742);
 color:#101216;
 font-weight:800;
 min-height:42px;
}
div.stButton>button:hover,
div.stDownloadButton>button:hover {
 border-color:#f5dfa8;
 color:#080a0d;
 background:#f0d99e;
}
.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
 background:#11151b !important;
 color:#f2f3f5 !important;
}
[data-testid="stFileUploader"] {
 background:rgba(17,21,27,.75);
 border:1px dashed rgba(214,180,106,.4);
 border-radius:14px;
 padding:10px;
}
[data-testid="stTabs"] button {color:#c5cbd3;}
hr {border-color:rgba(214,180,106,.18);}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
defaults = {
 "logged_in":False,
 "login_time":None,
 "journal":[],
 "analysis_history":[],
 "last_result":None,
 "last_df":None
}

for key,value in defaults.items():
 if key not in st.session_state:
  st.session_state[key] = value

# ---------------- OWNER LOGIN ----------------
if not st.session_state.logged_in:

 st.markdown(
  '<div class="king-brand">PRIVATE TRADING INTELLIGENCE</div>',
  unsafe_allow_html=True
 )
 st.markdown(
  '<div class="king-title">SMC <span style="color:#d6b46a">KING</span></div>',
  unsafe_allow_html=True
 )
 st.markdown(
  '<div class="king-sub">SCALPER AI · STRUCTURE · LIQUIDITY · PRECISION</div>',
  unsafe_allow_html=True
 )

 with st.container(border=True):
  st.subheader("Owner access")
  email = st.text_input("Owner Gmail",placeholder="Enter owner Gmail")

  if st.button("UNLOCK DASHBOARD",use_container_width=True):
   if email.strip().lower() == OWNER_GMAIL.lower():
    st.session_state.logged_in = True
    st.session_state.login_time = datetime.now().timestamp()
    st.rerun()
   else:
    st.error("Access denied. Check the Gmail address.")

 st.caption(
  "Security note: this preserves the original email-only login. "
  "It is not strong authentication for a public production app."
 )
 st.stop()

# Login expires after 24 hours
if st.session_state.login_time and (
 datetime.now().timestamp()-st.session_state.login_time > 86400
):
 st.session_state.logged_in = False
 st.session_state.login_time = None
 st.rerun()

# ---------------- CSV DATA CLEANING ----------------
def normalise_columns(df):
 df = df.copy()

 df.columns = [
  str(c).strip().lower()
  .replace("<","").replace(">","").replace(" ","_")
  for c in df.columns
 ]

 aliases = {
  "date":"time",
  "datetime":"time",
  "timestamp":"time",
  "tickvol":"volume",
  "tick_volume":"volume",
  "vol":"volume",
  "o":"open",
  "h":"high",
  "l":"low",
  "c":"close"
 }

 df = df.rename(columns={
  c:aliases.get(c,c) for c in df.columns
 })

 required = ["open","high","low","close"]
 missing = [c for c in required if c not in df.columns]

 if missing:
  raise ValueError(
   "CSV is missing required columns: "+", ".join(missing)
  )

 for c in required:
  df[c] = pd.to_numeric(df[c],errors="coerce")

 if "volume" in df.columns:
  df["volume"] = pd.to_numeric(df["volume"],errors="coerce")

 if "time" in df.columns:
  df["time"] = pd.to_datetime(df["time"],errors="coerce")
 else:
  df["time"] = np.arange(len(df))

 df = df.dropna(subset=required).reset_index(drop=True)

 df = df[
  (df["high"]>=df["low"]) &
  (df["high"]>=df[["open","close"]].max(axis=1)) &
  (df["low"]<=df[["open","close"]].min(axis=1))
 ]

 if len(df)<30:
  raise ValueError(
   "Please upload at least 30 valid candles. "
   "100–500 candles is better."
  )

 return df.reset_index(drop=True)

# ---------------- SWING DETECTION ----------------
def swings(df,left=2,right=2):
 highs=[]
 lows=[]

 for i in range(left,len(df)-right):
  h=df.high.iloc[i]
  l=df.low.iloc[i]
  window_high=df.high.iloc[i-left:i+right+1]
  window_low=df.low.iloc[i-left:i+right+1]

  if h>=window_high.max() and (window_high==h).sum()==1:
   highs.append((i,float(h)))

  if l<=window_low.min() and (window_low==l).sum()==1:
   lows.append((i,float(l)))

 return highs,lows

# ---------------- SMC ANALYSIS ENGINE ----------------
def analyse_smc(df,swing_left=2,swing_right=2,sweep_lookback=20):

 sh,sl=swings(df,swing_left,swing_right)
 last=len(df)-1
 current=df.iloc[last]
 close=float(current.close)

 events=[]
 zones=[]
 structure="UNCONFIRMED"
 bias="NEUTRAL"

 prior_highs=[(i,p) for i,p in sh if i<last]
 prior_lows=[(i,p) for i,p in sl if i<last]

 latest_high=prior_highs[-1] if prior_highs else None
 latest_low=prior_lows[-1] if prior_lows else None

 # Break of structure
 if latest_high and close>latest_high[1]:
  structure="BULLISH BOS"
  bias="BULLISH"
  events.append(("BOS","Bullish",latest_high[1],last))

 elif latest_low and close<latest_low[1]:
  structure="BEARISH BOS"
  bias="BEARISH"
  events.append(("BOS","Bearish",latest_low[1],last))

 else:
  if latest_high and latest_low:
   prior_close=float(df.close.iloc[max(0,last-5)])
   if close>prior_close:
    bias="BULLISH"
   elif close<prior_close:
    bias="BEARISH"

 # Liquidity sweep
 start=max(0,last-sweep_lookback)
 previous=df.iloc[start:last]

 if len(previous):
  ref_high=float(previous.high.max())
  ref_low=float(previous.low.min())

  if float(current.high)>ref_high and close<ref_high:
   events.append((
    "Liquidity sweep",
    "Buy-side swept; close returned below",
    ref_high,last
   ))

  if float(current.low)<ref_low and close>ref_low:
   events.append((
    "Liquidity sweep",
    "Sell-side swept; close returned above",
    ref_low,last
   ))

 # Fair Value Gaps
 for i in range(max(2,last-30),last+1):
  a=df.iloc[i-2]
  c=df.iloc[i]

  if float(a.high)<float(c.low):
   zones.append({
    "type":"Bullish FVG",
    "low":float(a.high),
    "high":float(c.low),
    "index":i
   })

  if float(a.low)>float(c.high):
   zones.append({
    "type":"Bearish FVG",
    "low":float(c.high),
    "high":float(a.low),
    "index":i
   })

 # Order block candidates
 if structure=="BULLISH BOS" and latest_high:
  for i in range(last-1,max(-1,last-12),-1):
   candle=df.iloc[i]
   if candle.close<candle.open:
    zones.append({
     "type":"Bullish order block",
     "low":float(candle.low),
     "high":float(candle.high),
     "index":i
    })
    break

 elif structure=="BEARISH BOS" and latest_low:
  for i in range(last-1,max(-1,last-12),-1):
   candle=df.iloc[i]
   if candle.close>candle.open:
    zones.append({
     "type":"Bearish order block",
     "low":float(candle.low),
     "high":float(candle.high),
     "index":i
    })
    break

 # Retest
 active_zones=[
  z for z in zones
  if z["index"]>=max(0,last-30)
 ]

 retests=[
  z for z in active_zones
  if z["low"]<=close<=z["high"]
 ]

 if retests:
  events.append((
   "Retest",
   "Current close is inside a detected zone",
   close,last
  ))

 # Premium / discount
 dealing_low=(
  latest_low[1] if latest_low
  else float(df.low.tail(50).min())
 )

 dealing_high=(
  latest_high[1] if latest_high
  else float(df.high.tail(50).max())
 )

 if dealing_high>dealing_low:
  midpoint=(dealing_high+dealing_low)/2
  location="DISCOUNT" if close<midpoint else "PREMIUM"
 else:
  midpoint=close
  location="UNKNOWN"

 # Transparent checklist score
 checks={
  "Directional structure":structure in ("BULLISH BOS","BEARISH BOS"),
  "Liquidity sweep":any(e[0]=="Liquidity sweep" for e in events),
  "FVG available":any("FVG" in z["type"] for z in zones),
  "Order block available":any("order block" in z["type"] for z in zones),
  "Retest":bool(retests)
 }

 score=sum(checks.values())

 if score>=3:
  status="SETUP TO REVIEW"
 elif score==2:
  status="WAIT FOR CONFIRMATION"
 else:
  status="NO COMPLETE SETUP"

 return {
  "bias":bias,
  "structure":structure,
  "events":events,
  "zones":active_zones,
  "retests":retests,
  "checks":checks,
  "score":score,
  "status":status,
  "midpoint":midpoint,
  "location":location,
  "last_close":close,
  "latest_high":latest_high,
  "latest_low":latest_low
}

# ---------------- CHART DISPLAY ----------------
def make_chart(df,result):
 plot=df.tail(120).copy()

 if np.issubdtype(plot["time"].dtype,np.number):
  x=plot["time"]
 else:
  x=plot["time"].astype(str)

 fig=go.Figure(data=[go.Candlestick(
  x=x,
  open=plot.open,
  high=plot.high,
  low=plot.low,
  close=plot.close,
  name="Price"
 )])

 for z in result["zones"][-8:]:
  fig.add_hrect(
   y0=z["low"],
   y1=z["high"],
   opacity=.15,
   line_width=1,
   annotation_text=z["type"],
   annotation_position="top left"
  )

 fig.add_hline(
  y=result["midpoint"],
  line_dash="dot",
  annotation_text="Range midpoint"
 )

 fig.update_layout(
  template="plotly_dark",
  height=480,
  margin=dict(l=10,r=10,t=25,b=10),
  paper_bgcolor="rgba(0,0,0,0)",
  plot_bgcolor="rgba(8,10,13,0.8)",
  xaxis_rangeslider_visible=False,
  legend=dict(orientation="h")
 )

 return fig

# ---------------- MAIN HEADER ----------------
left,right=st.columns([3,1])

with left:
 st.markdown(
  '<div class="king-brand">PRIVATE TRADING INTELLIGENCE</div>',
  unsafe_allow_html=True
 )
 st.markdown(
  '<div class="king-title">SMC <span style="color:#d6b46a">KING</span></div>',
  unsafe_allow_html=True
 )
 st.markdown(
  '<div class="king-sub">SCALPER AI · MARKET STRUCTURE · LIQUIDITY</div>',
  unsafe_allow_html=True
 )

with right:
 st.markdown(
  '<div class="panel"><div class="metric-label">SYSTEM MODE</div>'
  '<div class="metric-value" style="font-size:17px">ANALYSIS</div>'
  '<div class="muted">Offline data upload</div></div>',
  unsafe_allow_html=True
 )

tabs=st.tabs([
 "DASHBOARD",
 "SMC ANALYSIS",
 "BACKTEST",
 "TRADE JOURNAL",
 "SETTINGS"
])

# ---------------- DASHBOARD ----------------
with tabs[0]:
 st.markdown("### Command centre")

 a,b,c,d=st.columns(4)

 with a:
  st.markdown(
   f'<div class="panel"><div class="metric-label">ANALYSES SAVED</div>'
   f'<div class="metric-value">{len(st.session_state.analysis_history)}</div></div>',
   unsafe_allow_html=True
  )

 with b:
  st.markdown(
   f'<div class="panel"><div class="metric-label">JOURNAL TRADES</div>'
   f'<div class="metric-value">{len(st.session_state.journal)}</div></div>',
   unsafe_allow_html=True
  )

 with c:
  wins=sum(
   1 for t in st.session_state.journal
   if t.get("result")=="Win"
  )

  total_closed=sum(
   1 for t in st.session_state.journal
   if t.get("result") in ("Win","Loss")
  )

  wr=(wins/total_closed*100) if total_closed else 0

  st.markdown(
   f'<div class="panel"><div class="metric-label">RECORDED WIN RATE</div>'
   f'<div class="metric-value">{wr:.1f}%</div></div>',
   unsafe_allow_html=True
  )

 with d:
  st.markdown(
   '<div class="panel"><div class="metric-label">DATA STATUS</div>'
   '<div class="metric-value" style="font-size:17px">UPLOAD</div></div>',
   unsafe_allow_html=True
  )

 st.info(
  "This build analyses historical candles you upload. "
  "It does not connect to live Deriv/MT5 prices or place orders."
 )

 st.markdown("#### Start an analysis")
 st.write(
  "Open **SMC ANALYSIS**, upload an MT5-exported OHLC CSV, "
  "and run the engine."
 )

# ---------------- SMC ANALYSIS ----------------
with tabs[1]:

 st.markdown("### Market structure analysis")

 st.caption(
  "Start with EURUSD · M5. The selected symbol and timeframe "
  "are labels for your uploaded file."
 )

 c1,c2,c3=st.columns(3)

 with c1:
  symbol=st.selectbox(
   "Symbol",
   ["EURUSD","GBPUSD","XAUUSD (GOLD)","OTHER"]
  )

 with c2:
  timeframe=st.selectbox(
   "Timeframe",
   ["M5","M1","M15","M30","H1","H4"]
  )

 with c3:
  profile=st.selectbox(
   "Analysis profile",
   ["SAFE","MEDIUM","AGGRESSIVE"]
  )

 uploaded=st.file_uploader(
  "Upload OHLC CSV exported from MT5",
  type=["csv"],
  key="ohlc_upload",
  help="Required: open, high, low, close. Time and volume are optional."
 )

 if uploaded:
  try:
   raw=pd.read_csv(uploaded,sep=None,engine="python")
   data=normalise_columns(raw)

   st.success(f"Loaded {len(data):,} valid candles.")

   with st.expander("Preview candle data"):
    st.dataframe(data.tail(12),use_container_width=True)

   if st.button("RUN SMC ANALYSIS",use_container_width=True):

    result=analyse_smc(data)

    st.session_state.last_result=result
    st.session_state.last_df=data

    st.session_state.analysis_history.append({
     "time":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
     "symbol":symbol,
     "timeframe":timeframe,
     "bias":result["bias"],
     "structure":result["structure"],
     "score":result["score"],
     "status":result["status"]
    })

    st.rerun()

  except Exception as e:
   st.error(f"Could not read this CSV: {e}")

 else:
  st.warning(
   "Upload a CSV to run real candle-based analysis. "
   "A screenshot alone cannot provide reliable OHLC calculations."
  )

 # Display latest analysis
 if st.session_state.last_result is not None:

  r=st.session_state.last_result
  df_last=st.session_state.last_df

  st.markdown("---")
  st.markdown("### Latest analysis")

  x1,x2,x3=st.columns(3)

  with x1:
   st.markdown(
    f'<div class="panel"><div class="metric-label">MARKET BIAS</div>'
    f'<div class="metric-value" style="font-size:20px">{r["bias"]}</div></div>',
    unsafe_allow_html=True
   )

  with x2:
   st.markdown(
    f'<div class="panel"><div class="metric-label">STRUCTURE</div>'
    f'<div class="metric-value" style="font-size:17px">{r["structure"]}</div></div>',
    unsafe_allow_html=True
   )

  with x3:
   st.markdown(
    f'<div class="panel"><div class="metric-label">CHECKLIST SCORE</div>'
    f'<div class="metric-value">{r["score"]}/5</div></div>',
    unsafe_allow_html=True
   )

  st.warning(
   r["status"]+
   " · Checklist score is not a win probability or a trade instruction."
  )

  st.plotly_chart(
   make_chart(df_last,r),
   use_container_width=True
  )

  st.markdown("#### Evidence checklist")

  for name,passed in r["checks"].items():
   st.write(("✅ " if passed else "— ")+name)

  st.markdown("#### Detected events")

  if r["events"]:
   for name,detail,level,idx in r["events"]:
    st.write(
     f"**{name}:** {detail} · level {level:.5f}"
    )
  else:
   st.write(
    "No qualifying sweep, BOS/CHoCH or retest event "
    "detected on the latest candle."
   )

  st.markdown("#### Detected zones")

  if r["zones"]:
   st.dataframe(
    pd.DataFrame([{
     "Zone":z["type"],
     "Low":z["low"],
     "High":z["high"],
     "Candle index":z["index"]
    } for z in r["zones"]]),
    use_container_width=True
   )
  else:
   st.write("No recent FVG or order-block candidate detected.")

  st.write(
   f"Range midpoint: `{r['midpoint']:.5f}` · "
   f"Current location: **{r['location']}**"
  )

  st.caption(
   "This is a rule-based OHLC engine, not machine-learning AI. "
   "Validate its detections against your chart before relying on them."
)
   
# ---------------- BACKTEST ----------------
with tabs[2]:

 st.markdown("### Historical rule test")

 st.caption(
  "This tests historical candle direction. It is not a broker "
  "execution simulator and does not model spread or slippage."
 )

 bt_file=st.file_uploader(
  "Upload a separate historical OHLC CSV",
  type=["csv"],
  key="bt_upload"
 )

 if bt_file:
  try:
   bt_data=normalise_columns(
    pd.read_csv(bt_file,sep=None,engine="python")
   )

   hold=st.number_input(
    "Candles to inspect after each setup",
    min_value=1,
    max_value=100,
    value=5
   )

   if st.button("RUN HISTORICAL CHECK",use_container_width=True):

    rows=[]
    step=max(1,len(bt_data)//250)

    for end in range(30,len(bt_data)-int(hold),step):

     sub=bt_data.iloc[:end+1].reset_index(drop=True)
     res=analyse_smc(sub)

     if res["score"]>=3 and res["bias"] in ("BULLISH","BEARISH"):

      entry=float(sub.close.iloc[-1])
      future=bt_data.iloc[end+1:end+1+int(hold)]

      if res["bias"]=="BULLISH":
       outcome=(
        "Up" if float(future.close.iloc[-1])>entry
        else "Down/Flat"
       )
       move=float(future.close.iloc[-1])-entry

      else:
       outcome=(
        "Down" if float(future.close.iloc[-1])<entry
        else "Up/Flat"
       )
       move=entry-float(future.close.iloc[-1])

      rows.append({
       "Candle index":end,
       "Bias":res["bias"],
       "Score":res["score"],
       "Entry close":entry,
       "Outcome":outcome,
       "Directional move":move
      })

    if rows:
     out=pd.DataFrame(rows)

     st.dataframe(out,use_container_width=True)

     good=out["Outcome"].isin(["Up","Down"]).sum()

     st.metric(
      "Directional outcomes",
      f"{good}/{len(out)}",
      f"{good/len(out)*100:.1f}%"
     )

     st.caption(
      "This is a basic close-to-close directional check, "
      "not a validated profitability or win-rate result."
     )

     st.download_button(
      "DOWNLOAD BACKTEST CSV",
      out.to_csv(index=False).encode(),
      "smc_backtest.csv",
      "text/csv",
      use_container_width=True
     )

    else:
     st.info(
      "No setups met the current checklist threshold in this file."
     )

  except Exception as e:
   st.error(f"Backtest file error: {e}")

# ---------------- TRADE JOURNAL ----------------
with tabs[3]:

 st.markdown("### Trade journal")

 with st.form("journal_form",clear_on_submit=True):

  c1,c2,c3=st.columns(3)

  with c1:
   j_symbol=st.selectbox(
    "Symbol",
    ["EURUSD","GBPUSD","XAUUSD","Other"],
    key="j_symbol"
   )

   j_side=st.selectbox(
    "Direction",
    ["Buy","Sell"]
   )

  with c2:
   j_entry=st.number_input(
    "Entry price",
    min_value=0.0,
    format="%.5f"
   )

   j_exit=st.number_input(
    "Exit price",
    min_value=0.0,
    format="%.5f"
   )

  with c3:
   j_risk=st.number_input(
    "Risk amount (account currency)",
    min_value=0.0,
    value=0.0
   )

   j_result=st.selectbox(
    "Outcome",
    ["Open","Win","Loss","Breakeven"]
   )

  j_note=st.text_area(
   "Setup notes",
   placeholder="Liquidity sweep, BOS, OB, FVG, reason for entry..."
  )

  submitted=st.form_submit_button(
   "SAVE JOURNAL ENTRY",
   use_container_width=True
  )

  if submitted:

   st.session_state.journal.append({
    "date":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "symbol":j_symbol,
    "direction":j_side,
    "entry":j_entry,
    "exit":j_exit,
    "risk_amount":j_risk,
    "result":j_result,
    "notes":j_note
   })

   st.success("Journal entry saved in this session.")

 if st.session_state.journal:

  jdf=pd.DataFrame(st.session_state.journal)

  st.dataframe(jdf,use_container_width=True)

  st.download_button(
   "DOWNLOAD JOURNAL CSV",
   jdf.to_csv(index=False).encode(),
   "smc_king_journal.csv",
   "text/csv",
   use_container_width=True
  )

 else:
  st.info("No trades recorded yet.")

# ---------------- SETTINGS ----------------
with tabs[4]:

 st.markdown("### Risk and application settings")

 risk=st.slider(
  "Risk per trade (%)",
  min_value=0.1,
  max_value=5.0,
  value=1.0,
  step=0.1
 )

 balance=st.number_input(
  "Account balance (enter manually)",
  min_value=0.0,
  value=100.0,
  step=10.0
 )

 stop_pips=st.number_input(
  "Stop-loss distance (pips)",
  min_value=0.1,
  value=20.0,
  step=0.5
 )

 pip_value=st.number_input(
  "Pip value per 1.00 lot (account currency)",
  min_value=0.01,
  value=10.0,
  step=0.5
 )

 if stop_pips>0 and pip_value>0:

  risk_cash=balance*risk/100
  lots=risk_cash/(stop_pips*pip_value)

  st.markdown(
   f'<div class="panel">'
   f'<div class="metric-label">ESTIMATED POSITION SIZE</div>'
   f'<div class="metric-value">{lots:.3f} lots</div>'
   f'<div class="muted">Risk budget: {risk_cash:.2f} · '
   f'Uses your manual inputs and assumed pip value.</div>'
   f'</div>',
   unsafe_allow_html=True
  )

 st.caption(
  "Lot size is an estimate. Contract size, tick value, "
  "account currency and symbol specifications differ by broker. "
  "Verify in your broker calculator before using."
 )

 st.markdown("---")

 st.write("**Connection status:** No live broker connection in this build.")
 st.write("**Market data status:** Upload-based historical OHLC only.")

 if st.button("LOG OUT",use_container_width=True):
  st.session_state.logged_in=False
  st.session_state.login_time=None
  st.rerun()

# ---------------- FOOTER ----------------
st.markdown("---")

st.caption(
 "SMC KING · Analysis and education tool only. "
 "No broker connection, live prices, guaranteed signals "
 "or automatic order execution."
    )
    
