import os, sys, time, asyncio, threading, datetime as dt
from http.server import BaseHTTPRequestHandler, HTTPServer
from zoneinfo import ZoneInfo

from telethon import TelegramClient, functions
from telethon.sessions import StringSession

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION = os.environ["SESSION_STRING"]

TARGET_USER = os.getenv("TARGET_USER", "RISKYASFUCK")
MESSAGE = os.getenv("MESSAGE", "RRR")
TZ = ZoneInfo(os.getenv("TIMEZONE", "Asia/Kolkata"))
TARGET = dt.datetime.fromisoformat(os.getenv("TARGET_TIME", "2026-12-11 16:00:00")).replace(tzinfo=TZ)
TARGET_TS = TARGET.timestamp()
# agar restart ke baad itni der se zyada late ho gaye to send nahi karega
MAX_LATE_SEC = float(os.getenv("MAX_LATE_SEC", "30"))


def log(*a):
    print(dt.datetime.now(TZ).strftime("%H:%M:%S.%f"), *a, flush=True)


def ntp_offset():
    """System clock aur NTP ka difference (sec). Fail ho to 0."""
    try:
        import ntplib
        c = ntplib.NTPClient()
        offs = []
        for _ in range(4):
            offs.append(c.request("pool.ntp.org", version=3, timeout=3).offset)
        offs.sort()
        return offs[len(offs) // 2]
    except Exception as e:
        log("NTP fail, system clock use hoga:", e)
        return 0.0


def health_server():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
        do_HEAD = do_GET
        def log_message(self, *a): pass
    port = int(os.getenv("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), H).serve_forever()


async def measure_one_way(client, n=7):
    rtts = []
    for _ in range(n):
        t = time.perf_counter()
        await client(functions.help.GetNearestDcRequest())
        rtts.append(time.perf_counter() - t)
        await asyncio.sleep(0.2)
    rtts.sort()
    return rtts[len(rtts) // 2] / 2  # median one-way


async def main():
    threading.Thread(target=health_server, daemon=True).start()

    client = TelegramClient(StringSession(SESSION), API_ID, API_HASH)
    await client.connect()
    if not await client.is_user_authorized():
        log("Session invalid! generate_session.py dobara chalao."); sys.exit(1)

    entity = await client.get_input_entity(TARGET_USER)  # pehle hi resolve
    offset = ntp_offset()
    now = time.time() + offset
    log(f"Target: {TARGET.isoformat()} | clock offset: {offset*1000:.1f} ms")

    if now > TARGET_TS + MAX_LATE_SEC:
        log("Target time nikal chuka hai, kuch nahi bhejunga."); await asyncio.Event().wait()

    # target se pehle tak connection warm rakho + latency measure karo
    lead = 0.15
    while TARGET_TS - (time.time() + offset) > 8:
        try:
            lead = await measure_one_way(client)
        except Exception as e:
            log("latency measure error:", e)
        left = TARGET_TS - (time.time() + offset)
        log(f"{left:.0f}s baaki | one-way latency ~{lead*1000:.0f} ms")
        await asyncio.sleep(min(30, max(1, left - 8)))

    lead = await measure_one_way(client, 5)
    fire_at = TARGET_TS - lead
    log(f"Armed. lead={lead*1000:.0f} ms")

    # last stretch: busy-wait for precision
    await asyncio.sleep(max(0, fire_at - (time.time() + offset) - 0.5))
    while time.time() + offset < fire_at:
        pass

    sent = False
    for attempt in range(3):
        try:
            await client.send_message(entity, MESSAGE)
            sent = True
            log(f"SENT '{MESSAGE}' to @{TARGET_USER}")
            break
        except Exception as e:
            log("send error, retry:", e)
    if not sent:
        log("FAILED to send")
    await asyncio.Event().wait()  # process zinda rakho (restart pe dobara na bheje)


if __name__ == "__main__":
    asyncio.run(main())
