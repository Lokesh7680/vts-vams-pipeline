from vts_pipeline.processors.camera_processor import detect_header_and_read
from vts_pipeline.services.drive_service import download_file
import pandas as pd
from vts_pipeline.services.bigquery_service import bq_client
import re
from vts_pipeline.services.bigquery_service import delete_existing_data
from vts_pipeline.config import CAR_TABLE

def process_car_file(file):

    filename = file["name"]
    print("Processing Car:", filename)

    file_stream = download_file(file["id"])

    if filename.lower().endswith((".xlsx", ".xlsm")):
        df = detect_header_and_read(file_stream, file_type="excel")
    else:
        df = detect_header_and_read(file_stream, file_type="csv")
    # Clean column names
    df.columns = (
        df.columns
        .str.strip()
        .str.upper()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )

    print("\nDetected columns:", df.columns.tolist())

    # Extract TERMINAL from filename
    match = re.search(r"CarData_\d+_(T\d)", filename)

    if not match:
        print("Could not extract terminal from", filename)
        return

    terminal = match.group(1)

    df["TERMINAL"] = terminal

    if "IN_UNIT" not in df.columns:
        print("IN_UNIT column not found")
        return

    # Extract LEG
    df["LEG"] = (
        df["IN_UNIT"]
        .astype(str)
        .str.upper()
        .str.extract(r"T\d\s*-\s*([A-Z])", expand=False)
    )

    required_cols = [
        "IN_DATE",
        "IN_UNIT",
        "IN_CAR_NO",
        "OUT_DATE",
        "OUT_UNIT",
        "OUT_CAR_NO",
        "STATUS",
        "TERMINAL",
        "LEG"
    ]

    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        print("Missing columns:", missing)
        return

    df = df[required_cols]

    df = df.astype(str)

    before_rows = len(df)

    df = df.dropna(how="all")

    after_rows = len(df)

    print(f"Removed {before_rows - after_rows} empty rows")

    # -----------------------------
    # Extract date for deletion
    # -----------------------------
    file_date = pd.to_datetime(df["IN_DATE"]).dt.date.iloc[0]

    delete_existing_data(
        CAR_TABLE,
        file_date,
        terminal,
        "IN_DATE"
    )

    print("\nSample rows preview (Car):")
    print(df.head(10))

    print("\nNull counts per column:")
    print(df.isna().sum())

    print("Total rows after cleaning:", len(df))

    bq_client.load_table_from_dataframe(df, CAR_TABLE).result()

    print(f"Loaded {len(df)} rows to {CAR_TABLE}")