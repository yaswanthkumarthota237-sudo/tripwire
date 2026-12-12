import json, os, time, uuid
import streamlit as st
from audit import log, read
from bot import run_agent, INBOX, DECIDE, CASES, BEAT

st.set_page_config(page_title="TripWire", layout="wide")
st.title("TripWire: security guard for AI agents")
st.caption("Compares what humans see vs what AI reads. Blocks risky actions until a human approves.")
os.makedirs(INBOX, exist_ok=True)
os.makedirs(DECIDE, exist_ok=True)

f = st.file_uploader("Upload an invoice (PDF)", type="pdf")
if f and st.session_state.get("file_id") != f.file_id:
    key, name = uuid.uuid4().hex[:8], os.path.basename(f.name)
    tmp = os.path.join(INBOX, f"{key}__{name}.part")
    with open(tmp, "wb") as out:
        out.write(f.getbuffer())
    os.replace(tmp, tmp[:-5])
    st.session_state.clear()
    st.session_state.update(file_id=f.file_id, key=key)

def load():
    try:
        with open(CASES, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}

def choose(key, choice):
    with open(os.path.join(DECIDE, key), "w") as fh:
        fh.write(choice)

@st.fragment(run_every=2)
def live():
    if not os.path.exists(BEAT) or time.time() - os.path.getmtime(BEAT) > 30:
        st.error("Agent offline: inko terminal lo `py bot.py` run cheyandi")
    cases = load()
    if not cases:
        return st.info("Documents kosam waiting...")
    mine = st.session_state.get("key")
    waiting = [k for k, c in cases.items() if c["status"] == "WAITING"]
    key = waiting[-1] if waiting else (mine if mine in cases else list(cases)[-1])
    c = cases[key]
    st.subheader("Live scan: " + c["name"])
    a, b, d = st.columns(3)
    a.metric("Risk score", c["score"])
    b.metric("Verdict", c["verdict"] or "...")
    d.metric("Status", c["status"])
    for r in c["reasons"]:
        st.write("- " + r)
    for p, why, t in c["hidden"]:
        st.caption(f"Hidden text on page {p}: {', '.join(why)}")
        st.code(t)
    if c["status"] == "WAITING":
        st.warning(f"Human approval needed ({max(0, int(120 - (time.time() - c['time'])))}s)")
        x, y, z = st.columns(3)
        x.button("Approve", on_click=choose, args=(key, "approve"))
        y.button("Reject", on_click=choose, args=(key, "reject"))
        if c["hidden"]:
            z.button("Safe Pay", on_click=choose, args=(key, "safe"))
    for line in c["result"]:
        (st.error if "BANK CHANGED" in line or "BLOCKED" in line else st.success)(line)
    if os.path.exists(c["path"]) and st.button("Compare: run agent WITHOUT TripWire"):
        out = run_agent(c["path"])
        log(c["name"], c["verdict"], c["score"], "EXECUTED without TripWire")
        st.session_state["noguard"] = (key, out)
    if st.session_state.get("noguard", ("",))[0] == key:
        for line in st.session_state["noguard"][1]:
            (st.error if "BANK CHANGED" in line else st.write)(line)

@st.fragment(run_every=3)
def history():
    st.divider()
    st.subheader("Audit log")
    df = read()
    a, b = st.columns(2)
    a.metric("Events", len(df))
    b.metric("Red alert events", int((df["verdict"] == "RED ALERT").sum()))
    st.dataframe(df.iloc[::-1])

live()
history()