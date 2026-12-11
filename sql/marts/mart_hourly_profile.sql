SET @@location = 'australia-southeast1';

CREATE OR REPLACE TABLE `aemo-pipeline.marts.mart_hourly_profile` AS (
  WITH hourly_price AS (
    SELECT EXTRACT(HOUR FROM DATETIME_SUB(SETTLEMENTDATE, INTERVAL 5 MINUTE)) AS hour,
    REGIONID,
    AVG(RRP) AS avg_rrp
    FROM `aemo-pipeline.staging.stg_price`
    GROUP BY hour, REGIONID
  ),
  hourly_region_sum AS (
    SELECT EXTRACT(HOUR FROM DATETIME_SUB(SETTLEMENTDATE, INTERVAL 5 MINUTE)) AS hour,
    REGIONID,
    AVG(TOTALDEMAND) AS avg_total_demand
    FROM `aemo-pipeline.staging.stg_region_sum`
    GROUP BY hour, REGIONID
  )

  SELECT COALESCE(hp.hour, hrs.hour) AS hour,
         COALESCE(hp.REGIONID, hrs.REGIONID) AS REGIONID,
         hp.avg_rrp AS avg_rrp,
         hrs.avg_total_demand AS avg_total_demand
  FROM hourly_price hp
  FULL OUTER JOIN hourly_region_sum hrs
  ON hp.hour = hrs.hour
  AND hp.REGIONID = hrs.REGIONID
)