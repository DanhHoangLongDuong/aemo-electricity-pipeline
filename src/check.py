import sys
import logging
from config import PROJECT_ID, MARKET_TZ, DAY_LAG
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

no_duplicates = f"""
    SELECT MARKET_DAY, REGIONID, COUNT(*) AS count
    FROM `{PROJECT_ID}.marts.mart_daily_region`
    GROUP BY MARKET_DAY, REGIONID
    HAVING count > 1;
"""

freshness_rows = client.query_and_wait(freshness).to_dataframe()
completeness_rows = client.query_and_wait(completeness).to_dataframe()
no_duplicates_rows = client.query_and_wait(no_duplicates).to_dataframe()


failed = []
if freshness_rows.iloc[0, 0] == datetime.now(MARKET_TZ).date() - timedelta(days=DAY_LAG):
    logger.info("freshness test passed")
else:
    logger.error(f"latest date ({freshness_rows.iloc[0, 0]}) in mart table is not the latest date")
    failed.append(f"freshness")

if completeness_rows.iloc[0, 1] == 5:
    logger.info("completeness test passed")
else:
    logger.error(f"latest date in mart table only has {completeness_rows.iloc[0, 1]} instead of 5")
    failed.append(f"Completeness")

if no_duplicates_rows.empty:
    logger.info("duplicates test passed")
else:
    logger.error(f"mart table contains {no_duplicates_rows.iloc[:, 2].count()} duplicates")
    failed.append(f"duplicates")
    
if failed:
    logger.error(f"Failed: {failed}")
    sys.exit(1)
    
logger.info(f"passed freshness, completeness, and duplicates tests check")