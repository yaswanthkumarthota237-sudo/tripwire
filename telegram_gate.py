import os, time, requests

API = "https://api.telegram.org/bot" + os.environ.get("TELEGRAM_TOKEN", "")

def _chat_id():
    if os.path.exists("tg_chat.txt"):
        return int(open("tg_chat.txt").read().strip())
    for u in reversed(requests.get(API + "/getUpdates", timeout=10).json().get("result", [])):
        if "message" in u:
            cid = u["message"]["chat"]["id"]
            open("tg_chat.txt", "w").write(str(cid))
            return cid
    raise RuntimeError("Send hi to your bot in Telegram first")

def ask(text, timeout=60):
    cid = _chat_id()
    res = requests.get(API + "/getUpdates", timeout=10).json().get("result", [])
    offset = res[-1]["update_id"] + 1 if res else 0
    kb = {"inline_keyboard": [[{"text": "Approve", "callback_data": "approve"}, {"text": "Reject", "callback_data": "reject"}]]}
    requests.post(API + "/sendMessage", json={"chat_id": cid, "text": text, "reply_markup": kb}, timeout=10)
    end = time.time() + timeout
    while time.time() < end:
        r = requests.get(API + "/getUpdates", params={"offset": offset, "timeout": 5}, timeout=15).json().get("result", [])
        for u in r:
            offset = u["update_id"] + 1
            cb = u.get("callback_query")
            if cb:
                requests.post(API + "/answerCallbackQuery", json={"callback_query_id": cb["id"], "text": "Done"}, timeout=10)
                return cb["data"]
    return "timeout"
