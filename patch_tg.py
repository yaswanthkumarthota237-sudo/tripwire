s = open("app.py", encoding="utf-8-sig").read()
if "telegram_gate" not in s:
    s = "from telegram_gate import ask\n" + s
    old = '            st.warning("Risky document. Human approval needed.")\n'
    new = old + '''            if st.button("Ask on Telegram"):
                with st.spinner("Waiting for Telegram (60s)..."):
                    d = ask("TripWire RED ALERT: " + f.name + " score " + str(res["score"]) + ". Approve agent actions?")
                if d == "approve":
                    st.session_state["right"] = run_agent(path)
                    log(f.name, res["verdict"], res["score"], "EXECUTED after Telegram approval")
                else:
                    st.session_state["right"] = ["BLOCKED via Telegram (" + str(d) + "). Nothing executed."]
                    log(f.name, res["verdict"], res["score"], "REJECTED via Telegram")
'''
    s = s.replace(old, new)
    open("app.py", "w", encoding="utf-8").write(s)
    print("patched")
