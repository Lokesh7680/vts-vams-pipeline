import pandas as pd

def detect_header_row(file_stream, required_cols, max_rows=30):
    """
    Detect the header row in Excel by scanning the first N rows
    and matching required column names.
    """

    file_stream.seek(0)

    preview = pd.read_excel(
        file_stream,
        sheet_name=0,
        header=None,
        nrows=max_rows,
        engine="openpyxl"
    )

    required = {c.lower() for c in required_cols}

    for i in range(len(preview)):
        row = (
            preview.iloc[i]
            .dropna()
            .astype(str)
            .str.lower()
            .tolist()
        )

        hits = sum(1 for c in required if c in row)

        if hits >= max(2, min(4, len(required))):
            return i

    return None

def read_first_two_sheets_autoheader(file_stream, required_cols):
    """
    Reads the first two sheets of an Excel file,
    automatically detecting the header row.
    """

    header_row = detect_header_row(file_stream, required_cols)

    if header_row is None:
        print("⚠ Header not detected. Defaulting to row 0")
        header_row = 0

    file_stream.seek(0)

    xls = pd.ExcelFile(file_stream, engine="openpyxl")

    frames = []

    for sheet in xls.sheet_names[:2]:

        df = pd.read_excel(
            xls,
            sheet_name=sheet,
            header=header_row
        )

        frames.append(df)

    df = pd.concat(frames, ignore_index=True)

    # remove unnamed columns
    df = df.loc[:, ~df.columns.astype(str).str.contains("^Unnamed")]

    # clean column names
    df.columns = df.columns.astype(str).str.strip()

    return df