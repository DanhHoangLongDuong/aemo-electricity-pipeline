import sys
import logging
from config import PROJECT_ID, MARKET_TZ, DAY_LAG, EXCEPTION_DATE, EXCEPTION_ROWS_COUNT, NORMAL_ROWS_COUNT
from google.cloud import bigquery
from datetime import datetime, timedelta



logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s: %(levelname)s: %(name)s: %(message)s"
)

client = bigquery.Client(project=PROJECT_ID)

freshness = f"""
    SELECT MAX(MARKET_DAY) AS newest_market_day
    FROM `{PROJECT_ID}.marts.mart_daily_region`;
"""

completeness = f"""
    SELECT MARKET_DAY AS newest_market_day, 
    COUNT(REGIONID) AS region_count
    FROM `{PROJECT_ID}.marts.mart_daily_region`
    GROUP BY MARKET_DAY
    QUALIFY ROW_NUMBER() OVER(ORDER BY MARKET_DAY DESC) = 1;
"""


def rows_check_query(table):
    rows = f"""
        SELECT MARKET_DAY, COUNT(*) as rows_count
        FROM `{PROJECT_ID}.staging.{table}`
        GROUP BY MARKET_DAY
    """
    rows_df = client.query_and_wait(rows).to_dataframe()
    return rows_df


def rows_check(table):
    rows_check_var = rows_check_query(table)
    
    rows_check_var["expected_rows"] = rows_check_var["MARKET_DAY"].apply(lambda x: EXCEPTION_ROWS_COUNT if x == EXCEPTION_DATE else NORMAL_ROWS_COUNT)
    
    rows_count, expected_rows = rows_check_var.iloc[:, 1], rows_check_var.iloc[:, 2]
    wrong_dates = rows_check_var[rows_count != expected_rows]["MARKET_DAY"].tolist()
    return wrong_dates
    

def no_duplicates(table): 
    no_duplicates_query = f"""
        SELECT SETTLEMENTDATE, REGIONID, COUNT(*) AS count, MARKET_DAY
        FROM `{PROJECT_ID}.staging.{table}`
        GROUP BY SETTLEMENTDATE, REGIONID, MARKET_DAY
        HAVING count > 1;
    """
    df = client.query_and_wait(no_duplicates_query).to_dataframe()
    df_list = df["MARKET_DAY"].tolist()
    return df_list
    
    
    
freshness_rows = client.query_and_wait(freshness).to_dataframe()
completeness_rows = client.query_and_wait(completeness).to_dataframe()
rows_check_price = rows_check("stg_price")
rows_check_region_sum = rows_check("stg_region_sum")
no_duplicates_price = no_duplicates("stg_price")
no_duplicates_region_sum = no_duplicates("stg_region_sum")


failed = []
if not rows_check_price:
    logger.info("rows_check_price test passed")
else:
    logger.error(f"dates: {rows_check_price} do not have expected number of rows")
    failed.append(f"rows_check_price")

if not rows_check_region_sum:
    logger.info("rows_check_region_sum test passed")
else:
    logger.error(f"dates: {rows_check_region_sum} do not have expected number of rows")
    failed.append(f"rows_check_region_sum")
    
if not no_duplicates_price:
    logger.info("no_duplicates_price test passed")
else:
    logger.error(f"dates: {set(no_duplicates_price)} have duplicates")
    failed.append(f"no_duplicates_price")

if not no_duplicates_region_sum:
    logger.info("no_duplicates_region_sum test passed")
else:
    logger.error(f"dates: {set(no_duplicates_region_sum)} have duplicates")
    failed.append(f"no_duplicates_region_sum")

if freshness_rows.iloc[0, 0] == datetime.now(MARKET_TZ).date() - timedelta(days=DAY_LAG):
    logger.info("freshness test passed")
else:
    logger.error(f"latest date ({freshness_rows.iloc[0, 0]}) in mart table is not the latest date")
    failed.append(f"freshness")

if completeness_rows.iloc[0, 1] == 5:
    logger.info("completeness test passed")
else:
    logger.error(f"latest date in mart table only has {completeness_rows.iloc[0, 1]} instead of 5")
    failed.append(f"completeness")
    
if failed:
    logger.error(f"Failed: {failed}")
    sys.exit(1)
    
logger.info(f"passed rows check, no duplicates tests, freshness, and completeness check")