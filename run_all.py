import os
import sys
import time
import json
import subprocess
import signal
import threading
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

# ─────────────────────────────────────────────────────────
#  BOT TOKENS — add/remove tokens here to control how many
#  bots run. Blank strings are skipped automatically.
# ─────────────────────────────────────────────────────────
TOKENS = [
    "8775924109:AAEWgF0TmWJDaB0pL-tNct3HohNJ8a5BjgQ",   # Bot 1
    "8691889922:AAFtaopTc3rjdg6IcOst6nj4W9eGouZfQe4",   # Bot 2
    "8670875205:AAEnv0iQm8AR78ND8WUeH2kJ04IwMANH1UY",   # Bot 3
    "8234530017:AAHRuILSAPEdc-1km-ntf9kpGrbzNGkcZmI",   # Bot 4
    "8625263051:AAGXQfPMfsjVQ7ptc3Gn5KOsxZZsmgtghnI",   # Bot 5
    "8677210492:AAGIhWU3xJqOsNCUPuFiH6ePOzzh94Wvfz8",   # Bot 6
    "8675660656:AAG-SWLf1OXZ9KpzlNlAvLbfmuPSYTGEyTs",   # Bot 7
    "8606839797:AAHkMBAd3qVsRqSVMVS5FiJDrbMC5ylTnW8",   # Bot 8
    "8726649162:AAHX2ELZUkwdSV7QHlXprUM8xSHdt8WHFBM",   # Bot 9
    "8626948633:AAHOMWztsY3N0mBUmjsO8Al5PK5Nh1N47W4",   # Bot 10
]

OWNER_ID = os.environ.get("OWNER_ID", "7547808629")
BOT_SCRIPT = os.path.join(os.path.dirname(__file__), "bots", "bot.py")
STATUS_FILE = os.path.join(os.path.dirname(__file__), "status.json")
PORT = int(os.environ.get("KEEPALIVE_PORT", 8099))

processes = []
bot_meta = {}  # index -> {pid, start_time, restart_count}


# ─────────────────────────────────────────────────────────
#  KEEP-ALIVE HTTP SERVER
#  Ping this URL every 5 min with UptimeRobot / cron-job.org
#  to prevent the Replit project from sleeping.
# ─────────────────────────────────────────────────────────
class PingHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        alive = sum(1 for p in processes if p.poll() is None)
        body = (
            f"✅ Abhi God Bot — ALIVE\n"
            f"🤖 Bots running: {alive}/{len(processes)}\n"
            f"🕐 {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass  # suppress default HTTP logs


def keepalive_server():
    for attempt_port in [PORT, 8000, 9000, 6000, 3000]:
        try:
            server = HTTPServer(("0.0.0.0", attempt_port), PingHandler)
            print(f"[KEEPALIVE] Ping server running on port {attempt_port}")
            server.serve_forever()
            return
        except OSError:
            print(f"[KEEPALIVE] Port {attempt_port} busy, trying next...")
    print("[KEEPALIVE] Could not bind to any port — skipping HTTP server")


def self_pinger():
    """
    Pings the public Replit URL every 4 minutes.
    This goes through Replit's infrastructure so the project is never marked idle,
    even when the browser is closed.
    """
    time.sleep(30)  # wait for server to be ready
    dev_domain = os.environ.get("REPLIT_DEV_DOMAIN", "")
    if dev_domain:
        url = f"https://{dev_domain}"
    else:
        url = f"http://127.0.0.1:{PORT}"
    print(f"[KEEPALIVE] Self-pinger target → {url}")
    while True:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "AbhiGodBot-Keepalive/1.0"})
            urllib.request.urlopen(req, timeout=15)
            print(f"[KEEPALIVE] Self-ping OK → {url}")
        except Exception as e:
            print(f"[KEEPALIVE] Self-ping failed: {e}")
        time.sleep(240)  # every 4 minutes


# ─────────────────────────────────────────────────────────

def write_status():
    data = {}
    for idx, meta in bot_meta.items():
        data[str(idx)] = meta
    try:
        with open(STATUS_FILE, "w") as f:
            json.dump(data, f)
    except Exception:
        pass


def status_writer_loop():
    while True:
        write_status()
        time.sleep(5)


def start_bot(index, token):
    env = os.environ.copy()
    env["BOT_TOKEN"] = token
    env["OWNER_ID"] = OWNER_ID
    env["BOT_INDEX"] = str(index)
    proc = subprocess.Popen(
        [sys.executable, BOT_SCRIPT],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=1,
        text=True,
    )
    now = datetime.now(timezone.utc).isoformat()
    prev_restarts = bot_meta.get(index, {}).get("restart_count", 0)
    bot_meta[index] = {
        "pid": proc.pid,
        "start_time": now,
        "restart_count": prev_restarts,
    }
    write_status()
    print(f"[RUNNER] Bot #{index+1} started — PID {proc.pid} — Token ...{token[-10:]}")
    return proc


def monitor_output(index, proc):
    def reader():
        for line in proc.stdout:
            print(f"[BOT-{index+1}] {line}", end="")

    t = threading.Thread(target=reader, daemon=True)
    t.start()


def shutdown(signum, frame):
    print("\n[RUNNER] Shutting down all bots...")
    for p in processes:
        try:
            p.terminate()
        except Exception:
            pass
    time.sleep(2)
    for p in processes:
        try:
            p.kill()
        except Exception:
            pass
    sys.exit(0)


signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)


def main():
    active_tokens = [(i, t) for i, t in enumerate(TOKENS) if t.strip()]
    if not active_tokens:
        print("[RUNNER] No tokens configured!")
        sys.exit(1)

    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"🤖 ABHI GOD BOT — MULTI RUNNER")
    print(f"🚀 Starting {len(active_tokens)} bot(s)...")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    for index, token in active_tokens:
        proc = start_bot(index, token)
        monitor_output(index, proc)
        processes.append(proc)
        time.sleep(1)

    # Background thread writes status.json every 5 seconds
    sw = threading.Thread(target=status_writer_loop, daemon=True)
    sw.start()

    # Keep-alive ping server in background thread
    ka = threading.Thread(target=keepalive_server, daemon=True)
    ka.start()

    # Self-pinger — hits own HTTP server every 4 min to prevent Replit idle shutdown
    sp = threading.Thread(target=self_pinger, daemon=True)
    sp.start()

    print(f"[RUNNER] All {len(processes)} bots running. Monitoring for crashes...")

    while True:
        for i, (index, token) in enumerate(active_tokens):
            proc = processes[i]
            ret = proc.poll()
            if ret is not None:
                print(f"[RUNNER] ⚠️  Bot #{index+1} exited (code {ret}). Restarting in 5s...")
                time.sleep(5)
                if index in bot_meta:
                    bot_meta[index]["restart_count"] = bot_meta[index].get("restart_count", 0) + 1
                new_proc = start_bot(index, token)
                monitor_output(index, new_proc)
                processes[i] = new_proc
        time.sleep(10)


if __name__ == "__main__":
    main()
