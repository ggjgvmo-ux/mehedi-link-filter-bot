#!/usr/bin/env python3
"""MEHEDI VAI - Link Filter Bot
Group e keu link / onno channel er username / gali dile message muche dey.
Admin der message muchbe na. 3 bar warning pele 1 ghonta mute.
Bot ke group e admin korte hobe (Delete messages + Ban users permission).
BotFather theke /setprivacy -> Disable korte hobe, na hole sob message dekhbe na.
"""
import json, os, re, time, urllib.request, urllib.error
from collections import defaultdict

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
# Nijer link gulo ekhane bosano, egulo muchbe na
ALLOWED = ["t.me/MINAL_X_OFFICIAL_TEAM999", "hgnice.bet", "neoxclub"]
BAD_WORDS = []  # chaile ekhane gali word jog koro
LINK_RE = re.compile(r"(https?://|www\.|t\.me/|@[A-Za-z0-9_]{5,})", re.I)
warns = defaultdict(int)
admin_cache = {}

def api(method, **params):
    data = json.dumps(params).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=35) as r:
            return json.loads(r.read())
    except Exception:
        return {"ok": False}

def is_admin(chat_id, user_id):
    key = (chat_id, user_id)
    if key in admin_cache and time.time() - admin_cache[key][1] < 300:
        return admin_cache[key][0]
    res = api("getChatMember", chat_id=chat_id, user_id=user_id)
    status = res.get("result", {}).get("status", "") if res.get("ok") else ""
    ok = status in ("creator", "administrator")
    admin_cache[key] = (ok, time.time())
    return ok

def handle(msg):
    chat = msg.get("chat", {})
    user = msg.get("from", {})
    text = msg.get("text") or msg.get("caption") or ""
    if chat.get("type") not in ("group", "supergroup"):
        if text.startswith("/start"):
            api("sendMessage", chat_id=chat["id"],
                text="🛡️ MEHEDI VAI Link Filter Bot\nAmake group e admin koro (Delete messages + Ban users), "
                     "tarpor group e keu link dile ami muche dibo.")
        return
    if user.get("is_bot"):
        return
    if text.startswith("/ping"):
        api("sendMessage", chat_id=chat["id"], text="🏓 Link filter bot live ache!")
        return
    bad = bool(LINK_RE.search(text)) or any(w in text.lower() for w in BAD_WORDS)
    if bad and any(a.lower() in text.lower() for a in ALLOWED):
        bad = False
    if not bad:
        return
    if is_admin(chat["id"], user["id"]):
        return
    api("deleteMessage", chat_id=chat["id"], message_id=msg["message_id"])
    key = (chat["id"], user["id"])
    warns[key] += 1
    name = user.get("first_name", "Bondhu")
    if warns[key] >= 3:
        api("restrictChatMember", chat_id=chat["id"], user_id=user["id"],
            permissions={"can_send_messages": False},
            until_date=int(time.time()) + 3600)
        warns[key] = 0
        api("sendMessage", chat_id=chat["id"],
            text=f"🔇 {name}, 3 bar link deoyay 1 ghonta mute kora holo.")
    else:
        api("sendMessage", chat_id=chat["id"],
            text=f"⚠️ {name}, group e link deoya nishedh! Warning {warns[key]}/3")

def main():
    if not TOKEN:
        print("BOT_TOKEN set koro age.")
        return
    print("Link filter bot chalu holo...")
    offset = 0
    while True:
        res = api("getUpdates", offset=offset, timeout=30,
                  allowed_updates=["message"])
        if not res.get("ok"):
            time.sleep(3)
            continue
        for upd in res.get("result", []):
            offset = upd["update_id"] + 1
            if "message" in upd:
                try:
                    handle(upd["message"])
                except Exception as e:
                    print("Error:", e)

if __name__ == "__main__":
    main()
