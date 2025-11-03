import subprocess
import threading
import time
import signal
import sys
import os
import server

# === Log helper ===
def log(msg):
    timestamp = time.strftime("[%Y-%m-%d %H:%M:%S]")
    line = f"{timestamp} {msg}"
    print(line)
    with open("ExternPythonApp.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")

# === Graceful shutdown ===
def handle_exit(signum=None, frame=None):
    log("Shutting down Python application...")
    os._exit(0)

signal.signal(signal.SIGINT, handle_exit)
signal.signal(signal.SIGTERM, handle_exit)

def main():
    log("=== Python Application Started ===")

    # 1. Start drive sync (optional if you use Google Drive)
    try:
        import drive_sync
        log("Starting Drive Sync thread...")
        threading.Thread(target=drive_sync.main, daemon=True).start()
    except Exception as e:
        log(f"Drive sync failed: {e}")

    # 2. Start main socket server
    log("Starting Socket Server...")
    try:
        server_thread = threading.Thread(target=server.main, daemon=True)
        server_thread.start()
    except Exception as e:
        log(f"Failed to start socket server: {e}")

    # 3. Keep alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        handle_exit()

if __name__ == "__main__":
    main()
