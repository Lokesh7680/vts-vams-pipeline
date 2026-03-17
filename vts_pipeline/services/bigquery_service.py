from google.cloud import bigquery
from vts_pipeline.config import CAMERA_TABLE, CAR_TABLE
import pandas as pd
from google.api_core.exceptions import NotFound
from google.cloud import bigquery
from vts_pipeline.config import BQ_PROJECT, BQ_DATASET, BQ_LOCATION
from vts_pipeline.services.drive_service import credentials
from vts_pipeline.config import BQ_LOCATION

bq_client = bigquery.Client(credentials=credentials, project=BQ_PROJECT)

def append_only(table, df):
    """
    Append dataframe rows into a BigQuery table.
    Table will be auto-created if it does not exist.
    """

    df = sanitize_for_bq(df)

    job = bq_client.load_table_from_dataframe(
        df,
        table,
        job_config=bigquery.LoadJobConfig(
            write_disposition="WRITE_APPEND",
            autodetect=True
        ),
        location=BQ_LOCATION
    )

    job.result()

    return job.output_rows
def ensure_dataset_exists():

    dataset_id = f"{BQ_PROJECT}.{BQ_DATASET}"
    dataset = bigquery.Dataset(dataset_id)
    dataset.location = BQ_LOCATION

    try:
        bq_client.get_dataset(dataset)

    except NotFound:
        print(f"Creating dataset: {dataset_id}")
        bq_client.create_dataset(dataset)

def create_tables_if_not_exist():

    camera_schema = [
        bigquery.SchemaField("DATE_TIME_ENTRY", "STRING"),
        bigquery.SchemaField("ZONE", "STRING"),
        bigquery.SchemaField("CAMERA_NAME", "STRING"),
        bigquery.SchemaField("VEHICLE_NUMBER", "STRING"),
        bigquery.SchemaField("TERMINAL", "STRING"),
        bigquery.SchemaField("CAMERA", "STRING"),
    ]

    car_schema = [
        bigquery.SchemaField("IN_DATE", "STRING"),
        bigquery.SchemaField("IN_UNIT", "STRING"),
        bigquery.SchemaField("IN_CAR_NO", "STRING"),
        bigquery.SchemaField("OUT_DATE", "STRING"),
        bigquery.SchemaField("OUT_UNIT", "STRING"),
        bigquery.SchemaField("OUT_CAR_NO", "STRING"),
        bigquery.SchemaField("STATUS", "STRING"),
        bigquery.SchemaField("TERMINAL", "STRING"),
        bigquery.SchemaField("LEG", "STRING"),
    ]

    tables = [
        (CAMERA_TABLE, camera_schema),
        (CAR_TABLE, car_schema)
    ]

    for table_id, schema in tables:

        try:
            bq_client.get_table(table_id)
            print(f"Table exists: {table_id}")

        except:
            table = bigquery.Table(table_id, schema=schema)
            bq_client.create_table(table)
            print(f"Created table: {table_id}")

def delete_existing_data(table, date_value, terminal, date_column):

    query = f"""
    DELETE FROM `{table}`
    WHERE DATE({date_column}) = '{date_value}'
    AND TERMINAL = '{terminal}'
    """

    print("\nDeleting existing data:")
    print(query)

    job = bq_client.query(query)
    job.result()

    print("Delete completed")

def sanitize_for_bq(df: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare dataframe for BigQuery insertion:
    - Replace NaN with None
    - Convert byte strings to UTF-8
    - Normalize mixed object columns to string
    """

    df = df.where(pd.notnull(df), None)

    obj_cols = df.select_dtypes(include=["object"]).columns

    for col in obj_cols:

        # decode byte values
        df[col] = df[col].map(
            lambda v: v.decode("utf-8") if isinstance(v, bytes) else v
        )

        # check mixed types
        types = {type(x) for x in df[col] if x is not None}

        if len(types) > 1:
            df[col] = df[col].astype(str)

    return df

def delete_existing_rows(table, report_date, terminal):
    """
    Delete existing rows for a given report_date and terminal.
    Prevents duplicate loads when reprocessing files.
    """

    zone_prefix = f"({terminal}%"

    print("\n---------------- DELETE CHECK ----------------")
    print("Target table :", table)
    print("Report date  :", report_date)
    print("Terminal     :", terminal)
    print("Zone filter  :", zone_prefix)

    try:

        # Count rows before deletion (debug safety)
        count_query = f"""
        SELECT COUNT(*) AS rows_to_delete
        FROM `{table}`
        WHERE report_date = @report_date
        AND Zone LIKE @zone_prefix
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("report_date", "DATE", report_date),
                bigquery.ScalarQueryParameter("zone_prefix", "STRING", zone_prefix)
            ]
        )

        result = bq_client.query(
            count_query,
            job_config=job_config,
            location=BQ_LOCATION
        ).result()

        rows_to_delete = list(result)[0].rows_to_delete

        print("Rows matching delete condition:", rows_to_delete)

        if rows_to_delete == 0:
            print("⚠️ WARNING: No rows matched deletion condition")

        # Perform deletion
        delete_query = f"""
        DELETE FROM `{table}`
        WHERE report_date = @report_date
        AND Zone LIKE @zone_prefix
        """

        job = bq_client.query(
            delete_query,
            job_config=job_config,
            location=BQ_LOCATION
        )

        job.result()

        print("🗑️ Rows deleted:", rows_to_delete)
        print("---------------------------------------------\n")

    except NotFound:
        print("ℹ️ Table does not exist yet — it will be created on first load\n")