# -*- coding: utf-8 -*-
import os
import io
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2 import service_account

# Google Drive API credentials
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']


def get_credentials_path():
    """Return correct path for credentials.json (works also in PyInstaller build)."""
    import sys
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS  # when running as .exe
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "credentials.json")


def get_service():
    """Authenticate with Google Drive using a service account."""
    creds = service_account.Credentials.from_service_account_file(
        get_credentials_path(), scopes=SCOPES
    )
    return build('drive', 'v3', credentials=creds)


def download_txt_files_from_drive(folder_id, dest_dir):
    """
    Download ONLY the most recently modified .txt file from the specified Google Drive folder.
    Returns a list with one file path (latest file), or an empty list if none found.
    """
    service = get_service()
    os.makedirs(dest_dir, exist_ok=True)

    # Query only text files, order by last modification date
    query = f"'{folder_id}' in parents and trashed=false and mimeType='text/plain'"
    results = service.files().list(
        q=query,
        fields="files(id, name, modifiedTime)",
        orderBy="modifiedTime desc",
        pageSize=1  # Only get the latest one
    ).execute()

    files = results.get('files', [])
    if not files:
        print("[DriveSync] No text files found in Drive folder.")
        return []

    latest = files[0]
    file_id = latest['id']
    file_name = latest['name']
    modified_time = latest['modifiedTime']

    print(f"[DriveSync] Latest file: {file_name} (modified {modified_time})")

    export_path = os.path.join(dest_dir, file_name)
    request = service.files().get_media(fileId=file_id)

    with io.FileIO(export_path, 'wb') as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            if status:
                print(f"[DriveSync] Downloading {file_name}: {int(status.progress() * 100)}%")

    print(f"[DriveSync] Saved → {export_path}")
    return [export_path]


def extract_rgb_from_file(filepath):
    """
    Extract RGB values (comma-separated) from a text file.
    Example line: 255, 128, 60
    """
    rgb_values = []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                parts = [p.strip() for p in line.strip().split(",")]
                if len(parts) == 3:
                    try:
                        r, g, b = map(float, parts)
                        rgb_values.append([r, g, b])
                    except ValueError:
                        continue
        print(f"[DriveSync] Extracted {len(rgb_values)} RGB values from {os.path.basename(filepath)}.")
        return rgb_values
    except Exception as e:
        print(f"[DriveSync] Failed to extract RGBs: {e}")
        return None
