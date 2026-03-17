BQ_PROJECT = "mahb-stream-3"
DATASET_ID = "BDAVAMS"

PROJECT_ID = "mahb-stream-3"


CAMERA_TABLE = f"{PROJECT_ID}.{DATASET_ID}.TEST_TB_VTS_CAMERA_DATA"
CAR_TABLE = f"{PROJECT_ID}.{DATASET_ID}.TEST_TB_VTS_CAR_DATA"

FOLDER_ID_T1 = "1hCt-EEcJdcoQTdV8MzuyegQBsLW-wCSX"
FOLDER_ID_T2 = "1q9Ety6UmL76IoXpw2u8ziJHCoQSLbmHY"

ARCHIVE_FOLDER_ID_T1 = "1gU-xbFPeIfv60QHn5KpPrMPO5tIRs0EZ"
ARCHIVE_FOLDER_ID_T2 = "1njUCq3McI6ZUaD8waVgl88CUKashu8Tp"

VAMS_TABLE = "TEST_TB_VAMS_DATA"

from datetime import date
import re

# ================================
# GOOGLE DRIVE FOLDERS
# ================================

DRIVE_FOLDERS_VAMS = {
    "T1": {
        "source": "1l7NeW13K20o22RO89dEq1rdncecJPwXm",
        "archive": "1gOWfg_cx0tK6726SsrbCIvbcR-MxbN6R"
    },
    "T2": {
        "source": "1HqijaNkJcXQB-v_nrptK0Xsot0P0k6xJ",
        "archive": "1cXnK5knhvByf8tTSvGxXire7hJIqsUPK"
    }
}

# ================================
# BIGQUERY CONFIG
# ================================

BQ_PROJECT = "mahb-stream-3"
BQ_DATASET = "BDAVAMS"
BQ_LOCATION = "asia-southeast1"

TABLE_VEHICLE_LOG = "TEST_TB_VAMS_VEHICLE_LOG"
TABLE_TXN = "TEST_TB_VAMS_TRANSACTION"

# ================================
# SCHEMA CHANGE CONFIG
# ================================

TXN_SCHEMA_CHANGE_DATE = date(2026, 1, 13)
NEW_TXN_COL_BQ = "Transaction_No"

# ================================
# FILE IDENTIFICATION
# ================================

TXN_NAME_KEYWORDS = ["TransactionReport"]
VEHLOG_NAME_KEYWORDS = ["VehicleLogReport"]

# ================================
# FILE VALIDATION
# ================================

DATE_RANGE_RE = re.compile(
    r"(?P<start>\d{8})\s*(?:-|\sto\s|to)\s*(?P<end>\d{8})",
    re.IGNORECASE
)

ALLOWED_EXTS = {".xlsx", ".xlsm"}

EXCLUDED_FILES = {
    "CarData_20260106_T2_112249.csv"
}