import time
import logging
from pathlib import Path
from config import PROJECT_ID, SQL_FOLDER
from google.cloud import bigquery



logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s: %(levelname)s: %(name)s: %(message)s"
)

client = bigquery.Client(project=PROJECT_ID)
stg_price = Path(f"{SQL_FOLDER}/staging/stg_price.sql").read_text(encoding="utf-8")
stg_region_sum = Path(f"{SQL_FOLDER}/staging/stg_region_sum.sql").read_text(encoding="utf-8")
mart_daily_region = Path(f"{SQL_FOLDER}/marts/mart_daily_region.sql").read_text(encoding="utf-8")
mart_hourly_profile = Path(f"{SQL_FOLDER}/marts/mart_hourly_profile.sql").read_text(encoding="utf-8")

parts = {
    "stg_price": stg_price,
    "stg_region_sum": stg_region_sum,
    "mart_daily_region": mart_daily_region,
    "mart_hourly_profile": mart_hourly_profile
}

total_time_start = time.perf_counter()

for part, query in parts.items():
    start = time.perf_counter()
    logger.info(f"running {part}")
    client.query_and_wait(query)
    end = time.perf_counter()
    logger.info(f"finish {part}, duration {(end - start):.1f}s")

total_time_end = time.perf_counter()

logger.info(f"Finish 3 files. Total duration: {(total_time_end - total_time_start):.1f}s")
