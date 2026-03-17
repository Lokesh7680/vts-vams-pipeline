from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2 import service_account
from google.cloud import bigquery
import io
import os

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/cloud-platform"
]

SERVICE_ACCOUNT_FILE = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")

if not SERVICE_ACCOUNT_FILE:
    raise ValueError("GOOGLE_APPLICATION_CREDENTIALS environment variable not set")

credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE,
    scopes=SCOPES
)

bq_client = bigquery.Client(credentials=credentials)

drive_service = build("drive", "v3", credentials=credentials)

def move_to_archive(file_id, archive_folder):
    """
    Move a processed file from source folder to archive folder in Google Drive.
    """

    file = drive_service.files().get(
        fileId=file_id,
        fields="parents",
        supportsAllDrives=True
    ).execute()

    previous_parents = ",".join(file.get("parents"))

    drive_service.files().update(
        fileId=file_id,
        addParents=archive_folder,
        removeParents=previous_parents,
        supportsAllDrives=True
    ).execute()

    print("Moved file to archive folder")

def download_excel_bytes(file_id, mime_type):
    """
    Download a Drive file and return it as BytesIO.
    Supports both Google Sheets and normal Excel files.
    """

    if mime_type == "application/vnd.google-apps.spreadsheet":
        request = drive_service.files().export_media(
            fileId=file_id,
            mimeType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    else:
        request = drive_service.files().get_media(fileId=file_id)

    file_stream = io.BytesIO()
    downloader = MediaIoBaseDownload(file_stream, request)

    done = False
    while not done:
        _, done = downloader.next_chunk()

    file_stream.seek(0)

    return file_stream


def list_drive_files(folder_id):

    all_files = []
    page_token = None

    while True:

        response = drive_service.files().list(
            q=f"'{folder_id}' in parents and trashed=false",
            fields="nextPageToken, files(id, name, mimeType)",
            pageSize=1000,
            pageToken=page_token,
            supportsAllDrives=True,
            includeItemsFromAllDrives=True
        ).execute()

        files = response.get("files", [])

        for f in files:
            if f["mimeType"] != "application/vnd.google-apps.folder":
                all_files.append(f)

        page_token = response.get("nextPageToken")

        if not page_token:
            break

    return all_files


def download_file(file_id):

    request = drive_service.files().get_media(fileId=file_id)

    file_stream = io.BytesIO()

    downloader = MediaIoBaseDownload(file_stream, request)

    done = False

    while not done:
        status, done = downloader.next_chunk()

    file_stream.seek(0)

    return file_stream


def move_file_to_archive(file_id, source_folder, archive_folder):

    drive_service.files().update(
        fileId=file_id,
        addParents=archive_folder,
        removeParents=source_folder,
        supportsAllDrives=True
    ).execute()