# -*- coding: utf-8 -*-
import os
import sys
import traceback
import datetime

# === SETUP LOG PATH ===
current_dir = os.path.dirname(os.path.abspath(__file__))
log_path = os.path.join(current_dir, "ue_boot_log.txt")


def log(msg: str):
    """Write log message with timestamp (safe for no-console build)."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}"

    # Try to print only if console exists
    try:
        if sys.stdout:
            print(line)
    except Exception:
        # Ignore if printing fails (e.g., --noconsole mode)
        pass

    # Always log to file
    try:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        # If logging fails, silently ignore to prevent crash
        pass


def main():
    """Main entry point for Unreal external Python application."""
    log("=== Unreal launched Python process ===")
    os.chdir(current_dir)
    sys.path.append(current_dir)
    log(f"Working directory set to: {os.getcwd()}")
    log(f"Python executable: {sys.executable}")

    # Try to import the main server
    try:
        import server
        log("Imported server.py successfully.")
    except Exception as imp_err:
        log(f"IMPORT FAILED: {imp_err}")
        raise

    # Optional imports
    try:
        import drive_sync
        import color_library
        log("Imported drive_sync.py and color_library.py successfully.")
    except Exception as imp2_err:
        log(f"Optional imports failed: {imp2_err}")

    # Run server
    try:
        log("Running server.main()...")
        server.main()
    except Exception as run_err:
        log(f"SERVER MAIN FAILED: {run_err}")
        with open(log_path, "a", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise


if __name__ == "__main__":
    try:
        main()
    except Exception as top_err:
        global_err_path = os.path.join(current_dir, "ue_boot_global_error.txt")
        try:
            with open(global_err_path, "a", encoding="utf-8") as f:
                f.write(f"[{datetime.datetime.now()}] Top-level crash: {top_err}\n")
                traceback.print_exc(file=f)
        except Exception:
            pass
