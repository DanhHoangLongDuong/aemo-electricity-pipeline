SET @@location = 'australia-southeast1';


CREATE OR REPLACE TABLE `aemo-pipeline.marts.mart_daily_region` AS (
  WITH mart_price AS (
    SELECT MARKET_DAY,
          REGIONID,
          AVG(RRP) AS avg_rrp,
          MIN(RRP) AS min_rrp,
          MAX(RRP) AS max_rrp,
          COUNTIF(RRP > 300) AS rrp_intervals_above_300,
          COUNTIF(RRP > 5000) AS rrp_intervals_above_5000,
          COUNTIF(RRP < 0) AS rrp_intervals_below_0
    FROM `aemo-pipeline.staging.stg_price`
    GROUP BY MARKET_DAY, REGIONID
  ),

  mart_region_sum AS (
    SELECT MARKET_DAY,
          REGIONID,
          MAX(TOTALDEMAND) AS max_total_demand
    FROM `aemo-pipeline.staging.stg_region_sum`
    GROUP BY MARKET_DAY, REGIONID
  )

  SELECT COALESCE(mart_price.MARKET_DAY, mart_region_sum.MARKET_DAY) AS MARKET_DAY,
         COALESCE(mart_price.REGIONID, mart_region_sum.REGIONID) AS REGIONID,
         mart_price.avg_rrp,
         mart_price.min_rrp,
         mart_price.max_rrp,
         mart_price.rrp_intervals_above_300,
         mart_price.rrp_intervals_above_5000,
         mart_price.rrp_intervals_below_0,
         mart_region_sum.max_total_demand
  FROM mart_price
  FULL OUTER JOIN mart_region_sum
  ON mart_price.MARKET_DAY = mart_region_sum.MARKET_DAY
  AND mart_price.REGIONID = mart_region_sum.REGIONID
);