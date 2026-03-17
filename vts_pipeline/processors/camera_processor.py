from vts_pipeline.services.drive_service import download_file
import pandas as pd
from vts_pipeline.services.bigquery_service import delete_existing_data
import re
from vts_pipeline.config import CAMERA_TABLE
from vts_pipeline.services.bigquery_service import bq_client

def process_camera_file(file):

    filename = file["name"]
    print("Processing Camera:", filename)

    file_stream = download_file(file["id"])

    df = detect_header_and_read(file_stream, file_type="excel")

    # Clean column names
    df.columns = (
        df.columns
        .str.strip()
        .str.upper()
        .str.replace(" ", "_")
        .str.replace(".", "")
    )

    # Detect S_No column dynamically
    sno_col = None
    for col in df.columns:
        if "NO" in col:
            sno_col = col
            break

    if sno_col:
        print(f"S_No column detected: {sno_col}")

        before_rows = len(df)

        df = df[df[sno_col].notna()]

        after_rows = len(df)

        print(f"Removed {before_rows - after_rows} rows where S_No is NULL")

        df = df.drop(columns=[sno_col])

    else:
        print("Warning: S_No column not found")

    # Extract TERMINAL & CAMERA
    match = re.search(r"(T\d)_(C\d)", filename)

    if not match:
        print("Could not extract terminal/camera from", filename)
        return

    terminal = match.group(1)
    camera = match.group(2)

    df["TERMINAL"] = terminal
    df["CAMERA"] = camera

    required_cols = [
        "DATE_TIME_ENTRY",
        "ZONE",
        "CAMERA_NAME",
        "VEHICLE_NUMBER",
        "TERMINAL",
        "CAMERA"
    ]

    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        print("Missing columns:", missing)
        print("Available columns:", df.columns.tolist())
        return

    df = df[required_cols]

    df = df.astype(str)

    # -----------------------------
    # Extract date for deletion
    # -----------------------------
    file_date = pd.to_datetime(df["DATE_TIME_ENTRY"]).dt.date.iloc[0]

    delete_existing_data(
        CAMERA_TABLE,
        file_date,
        terminal,
        "DATE_TIME_ENTRY"
    )

    # Preview sample rows
    print("\nSample rows preview (Camera):")
    print(df.head(10))

    print("\nNull counts per column:")
    print(df.isna().sum())

    print("Total rows after cleaning:", len(df))

    bq_client.load_table_from_dataframe(df, CAMERA_TABLE).result()

    print(f"Loaded {len(df)} rows to {CAMERA_TABLE}")

def detect_header_and_read(file_stream, file_type="excel"):
    """
    Robust header detection for camera Excel files.
    Detects header row dynamically by scanning first 20 rows.
    """

    if file_type == "excel":
        preview = pd.read_excel(file_stream, header=None, nrows=20)
    else:
        preview = pd.read_csv(file_stream, header=None, nrows=20)

    header_row = None

    for i in range(len(preview)):
        row_values = preview.iloc[i].astype(str).str.upper().tolist()

        if any("DATE" in val for val in row_values) and \
           any("TIME" in val for val in row_values):
            header_row = i
            break

    if header_row is None:
        print("⚠ Header not confidently detected. Defaulting to row 1.")
        header_row = 1

    print(f"Header detected at row: {header_row}")

    file_stream.seek(0)

    if file_type == "excel":
        df = pd.read_excel(file_stream, header=header_row)
    else:
        df = pd.read_csv(file_stream, header=header_row)

    return df  