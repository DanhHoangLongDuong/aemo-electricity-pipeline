import logging
from config import PROJECT_ID, B_TO_GB, STORAGE_LIMIT, QUERIES_LIMIT, WARNING_PERCENT
from google.cloud import bigquery

logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s: %(levelname)s: %(name)s: %(message)s"
)

client = bigquery.Client(project=PROJECT_ID)

storage_query = f"""
    WITH total_table AS
    (SELECT table_schema AS dataset,
            total_billable_bytes AS bytes
    FROM `{PROJECT_ID}.marts.INFORMATION_SCHEMA.PARTITIONS`

    UNION ALL

    SELECT table_schema AS dataset,
           total_billable_bytes AS bytes
    FROM `{PROJECT_ID}.raw.INFORMATION_SCHEMA.PARTITIONS`)

    SELECT SUM(bytes) AS total_bytes FROM total_table
;
"""

bytes_queried_query = f"""
    SELECT total_bytes_billed 
    FROM `{PROJECT_ID}.region-australia-southeast1.INFORMATION_SCHEMA.JOBS_BY_PROJECT`
    WHERE FORMAT_TIMESTAMP('%Y-%m', creation_time) = FORMAT_TIMESTAMP('%Y-%m', CURRENT_DATE)
"""


storage = client.query_and_wait(storage_query).to_dataframe()
bytes_queried = client.query_and_wait(bytes_queried_query).to_dataframe()

storage_gb = storage.iloc[0, 0] / B_TO_GB
total_gb_queried = bytes_queried.iloc[:, 0].sum() / B_TO_GB

storage_gb_pct = storage_gb / STORAGE_LIMIT * 100.0
query_usage_pct = total_gb_queried / QUERIES_LIMIT * 100.0

if storage_gb_pct > WARNING_PERCENT:
    logger.warning("Storage running low")
if query_usage_pct > WARNING_PERCENT:
    logger.warning("query usage near cap")
    
logger.info(f"Storage: {storage_gb:.2f} / {STORAGE_LIMIT} GB ({storage_gb_pct:.2f} %)")
logger.info(f"Usage: {total_gb_queried:.2f} / {QUERIES_LIMIT} GB ({query_usage_pct:.2f} %)")

