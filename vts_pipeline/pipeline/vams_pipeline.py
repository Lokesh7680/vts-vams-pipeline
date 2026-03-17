from vts_pipeline.services.bigquery_service import ensure_dataset_exists

from datetime import datetime

from vts_pipeline.config import (
    BQ_PROJECT,
    BQ_DATASET,
    TABLE_VEHICLE_LOG,
    TABLE_TXN,
    DATE_RANGE_RE
)

from vts_pipeline.services.drive_service import download_excel_bytes, move_to_archive
from vts_pipeline.services.bigquery_service import delete_existing_rows, append_only

from vts_pipeline.processors.vehicle_log_processor import transform_vehicle_log
from vts_pipeline.processors.transaction_processor import transform_transaction

from vts_pipeline.processors.utils.excel_utils import read_first_two_sheets_autoheader

from vts_pipeline.config import DRIVE_FOLDERS_VAMS, ALLOWED_EXTS
from vts_pipeline.services.drive_service import drive_service

def run_vams_pipeline():

    print("Starting VAMS pipeline...")

    for terminal, folders in DRIVE_FOLDERS_VAMS.items():

        source_folder = folders["source"]
        archive_folder = folders["archive"]

        print(f"\nProcessing {terminal} folder")

        results = drive_service.files().list(
            q=f"'{source_folder}' in parents and trashed=false",
            fields="files(id,name,mimeType)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True
        ).execute()

        files = results.get("files", [])

        print("Files found:", len(files))

        for f in files:

            # Skip non-Excel files
            if not any(f["name"].endswith(ext) for ext in ALLOWED_EXTS):
                continue

            try:
                process_file(f, terminal, archive_folder)

            except Exception as e:
                print("❌ Failed:", f["name"], e)

    print("\nVAMS pipeline completed")

def process_file(file, terminal, archive_folder):

    name = file["name"]
    file_id = file["id"]
    mime = file["mimeType"]

    print("\n========================================")
    print("Processing file :", name)
    print("Terminal        :", terminal)
    print("========================================")

    # Download file
    fh = download_excel_bytes(file_id, mime)

    # Extract report date from filename
    start_date = datetime.strptime(
        DATE_RANGE_RE.search(name).group("start"),
        "%Y%m%d"
    ).date()

    # VEHICLE LOG REPORT
    if "VehicleLogReport" in name:

        df = read_first_two_sheets_autoheader(
            fh,
            ["Vehicle Number", "Entry Time", "Exit Time"]
        )

        df = transform_vehicle_log(df)

        table = f"{BQ_PROJECT}.{BQ_DATASET}.{TABLE_VEHICLE_LOG}"

    # TRANSACTION REPORT
    else:

        df = read_first_two_sheets_autoheader(
            fh,
            ["Vehicle Number", "Entry Time", "Exit Time", "Payment Status"]
        )

        df = transform_transaction(df, start_date)

        table = f"{BQ_PROJECT}.{BQ_DATASET}.{TABLE_TXN}"

    df["report_date"] = start_date

    # Remove existing rows to prevent duplicates
    delete_existing_rows(table, start_date, terminal)

    print("Rows in dataframe:", len(df))
    print("Loading data into BigQuery...")

    rows = append_only(table, df)

    # Archive processed file
    move_to_archive(file_id, archive_folder)

    print(f"{terminal} Loaded", rows)