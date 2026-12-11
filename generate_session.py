# Apne laptop/phone (Termux) pe chalao, Render pe nahi.
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

api_id = int(input("API_ID: "))
api_hash = input("API_HASH: ").strip()
with TelegramClient(StringSession(), api_id, api_hash) as c:
    print("\nSESSION_STRING (secret rakho, kisi ko mat do):\n")
    print(c.session.save())
