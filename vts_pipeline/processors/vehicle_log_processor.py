def transform_vehicle_log(df):
    """
    Clean and standardize Vehicle Log report columns
    before loading to BigQuery.
    """

    df = df.rename(columns={
        "No": "S_No",
        "Vehicle Number": "Vehicle_Number",
        "Entry Time": "Entry_Time",
        "Exit Time": "Exit_Time",
        "Actual Duration": "Actual_Duration",
        "Charge Amount": "Charge_Amount",
        "Parking Zone": "Zone",
        "Parking Lane": "Lane"
    })

    # Remove unused column if present
    df.drop(columns=["Location"], errors="ignore", inplace=True)

    return df
