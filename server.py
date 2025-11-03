import os
import socket
import json
import traceback
from drive_sync import download_txt_files_from_drive
from color_library import process_color_collections

FOLDER_ID = "1eAkwwHtQKnbTXRpkhXFl6MYPLiFGU3T-"
HOST = "127.0.0.1"
PORT = 65432

def main():
    log_path = os.path.join(os.getcwd(), "server_runtime_log.txt")

    def log(msg):
        print(msg)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(msg + "\n")

    try:
        log(f"[Socket] Listening on {HOST}:{PORT}")
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen(1)

        while True:
            client_socket, addr = server_socket.accept()
            log(f"[Socket] Connection received from {addr}")

            try:
                data = client_socket.recv(1024).decode(errors="ignore").strip()
                if data == "SYNC":
                    log("[Server] Sync request received from Unreal.")
                    client_socket.sendall(b"OK_READY\n")

                    # --- Fetch color data ---
                    os.makedirs("ColorCollections", exist_ok=True)
                    os.makedirs("Processed", exist_ok=True)

                    try:
                        downloaded = download_txt_files_from_drive(FOLDER_ID, "ColorCollections")
                        json_path = process_color_collections("ColorCollections", "Processed")
                        log(f"[Server] Processed to {json_path}")
                    except Exception as drive_err:
                        log(f"[Server] Drive or color processing failed: {drive_err}")
                        traceback.print_exc(file=open(log_path, "a", encoding="utf-8"))
                        client_socket.sendall(b"ERROR_PROCESSING\n")
                        client_socket.close()
                        continue

                    if not os.path.exists(json_path):
                        log(f"[Server] JSON file not found: {json_path}")
                        client_socket.sendall(b"ERROR_NO_JSON\n")
                        client_socket.close()
                        continue

                    with open(json_path, "r", encoding="utf-8") as f:
                        json_text = f.read()

                    payload = f"OK_READY\nJSON_START\n{json_text}\nJSON_END\nENDMSG"
                    try:
                        client_socket.sendall(payload.encode("utf-8"))
                        log(f"[Server] Sent JSON ({len(json_text)} bytes) to Unreal.")
                    except Exception as send_err:
                        log(f"[Server] Error sending payload: {send_err}")
                        traceback.print_exc(file=open(log_path, "a", encoding="utf-8"))

                    ack = client_socket.recv(1024).decode(errors="ignore").strip()
                    if ack == "THANKS":
                        log("[Server] Unreal confirmed receipt. Closing socket.")
                    else:
                        log(f"[Server] Unexpected response: {ack}")

            except Exception as conn_err:
                log(f"[Server] Connection error: {conn_err}")
                traceback.print_exc(file=open(log_path, "a", encoding="utf-8"))

            finally:
                client_socket.close()
                log("[Socket] Connection closed.\n")

    except Exception as top_err:
        log(f"[Server] FATAL ERROR: {top_err}")
        traceback.print_exc(file=open(log_path, "a", encoding="utf-8"))
