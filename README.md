# Scheduled Telegram Userbot

Exact `TARGET_TIME` pe `@TARGET_USER` ko `MESSAGE` DM karta hai (NTP sync + latency compensation).

## 1. API keys
https://my.telegram.org -> API development tools -> `API_ID` aur `API_HASH`.

## 2. Session string (local pe)
    pip install telethon
    python generate_session.py

## 3. Render deploy
- GitHub pe repo push karo -> Render -> New -> **Background Worker** (paid) ya **Web Service** (free).
- Build: `pip install -r requirements.txt`
- Start: `python main.py`
- Env vars: `API_ID`, `API_HASH`, `SESSION_STRING`, `PYTHON_VERSION=3.11.9`
  (optional: `TARGET_USER`, `MESSAGE`, `TARGET_TIME`, `TIMEZONE`)

## Free Web Service ka dhyan
Free plan 15 min idle pe so jaata hai. UptimeRobot se `https://<app>.onrender.com/` har 5 min ping karo,
aur deploy 3:30 PM se pehle kar do. Safe option: paid Background Worker.

Time nikalne ke baad restart hone pe (30s se zyada late) message **nahi** bhejega.
