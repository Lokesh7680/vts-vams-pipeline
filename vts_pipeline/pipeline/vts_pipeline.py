from vts_pipeline.config import *
from vts_pipeline.services.drive_service import list_drive_files, move_file_to_archive
from vts_pipeline.processors.camera_processor import process_camera_file
from vts_pipeline.processors.car_processor import process_car_file
from vts_pipeline.services.bigquery_service import create_tables_if_not_exist

def run_vts_pipeline():

    # create_tables_if_not_exist()

    folders = {
        "T1": (FOLDER_ID_T1, ARCHIVE_FOLDER_ID_T1),
        "T2": (FOLDER_ID_T2, ARCHIVE_FOLDER_ID_T2)
    }

    processed = 0
    skipped = 0

    for terminal, (folder_id, archive_folder) in folders.items():

        files = list_drive_files(folder_id)

        for file in files:

            filename = file["name"]

            if filename in EXCLUDED_FILES:
                skipped += 1
                continue

            try:

                if filename.startswith("CarData"):
                    process_car_file(file)

                elif filename.lower().endswith((".xlsx", ".xlsm")):
                    process_camera_file(file)

                elif filename.lower().endswith(".csv"):
                    process_car_file(file)

                move_file_to_archive(file["id"], folder_id, archive_folder)

                processed += 1

            except Exception as e:

                print("Error:", filename, e)

                skipped += 1

    print("Processed:", processed)
    print("Skipped:", skipped)