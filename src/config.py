import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta



load_dotenv()

PROJECT_ID = os.getenv("GCP_project")
if not PROJECT_ID:
    raise ValueError("GCP_project is not set. Add it to .env")

BIGQUERY_DATASET = "raw"
NEMWEB_URL = "https://nemweb.com.au/Reports/ARCHIVE/DispatchIS_Reports/"
MARKET_TZ = timezone(timedelta(hours=10))

RETRY_ATTEMPT = 5
TIMEOUT = 30
PAUSE = 3

DAY_LAG = 2
DAY_BACK = 365
B_TO_GB = 1073741824
STORAGE_LIMIT = 2.5
QUERIES_LIMIT = 250
WARNING_PERCENT = 90

TOP_FOLDER = Path(__file__).resolve().parent.parent
DATA_FOLDER = TOP_FOLDER / "data" / "raw"
SQL_FOLDER = TOP_FOLDER / "sql"

#exception
NORMAL_ROWS_COUNT = 1440
EXCEPTION_DATE = datetime.strptime("2026-03-10", "%Y-%m-%d").date()
EXCEPTION_ROWS_COUNT = 1335