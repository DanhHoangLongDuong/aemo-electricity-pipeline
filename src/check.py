import time
import logging
from pathlib import Path
from config import PROJECT_ID
from google.cloud import bigquery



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

