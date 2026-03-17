from vts_pipeline.config import TXN_SCHEMA_CHANGE_DATE


def transform_transaction(df, report_date):
    """
    Clean and standardize Transaction Report columns
    before loading into BigQuery.
    """

    rename_map = {
        "No": "S_No",
        "Transaction Date": "Transaction_Date",
        "Vehicle Number": "Vehicle_Number",
        "Entry Time": "Entry_Time",
        "Exit Time": "Exit_Time",
        "Actual Duration": "Actual_Duration",
        "Payment Type": "Payment_Type",
        "Payment Status": "Payment_Status",
        "Charge Amount": "Charge_Amount",
        "Payment Date": "Payment_Date",
        "Payment Ref.": "Payment_Ref",
        "Parking Zone": "Zone",
        "Parking Lane": "Lane",
    }

    # New column introduced after schema change
    if report_date >= TXN_SCHEMA_CHANGE_DATE:
        rename_map["Transaction No"] = "Transaction_No"

    df = df.rename(columns=rename_map)

    # Remove unused column if present
    df.drop(columns=["Location"], errors="ignore", inplace=True)

    # Ensure Transaction_No column exists after schema change
    if report_date >= TXN_SCHEMA_CHANGE_DATE and "Transaction_No" not in df.columns:
        df["Transaction_No"] = None

    return df