from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, sum as _sum, round, when, count
import sys

print("--- STARTING GOLD ANALYTICS ---")
spark = SparkSession.builder \
    .appName("IST3134_Gold_Analytics") \
    .getOrCreate()

s3_bucket = "s3://bigdata-smartmeter"

try:
    print("--- LOADING SILVER DATA ---")
    silver_df = spark.read.parquet(f"{s3_bucket}/silver/enriched_daily_data/")
    silver_df.createOrReplaceTempView("silver_data")

    print("--- 1. TARIFF ANALYSIS ---")
    tariff_df = spark.sql("""
        SELECT 
            stdorToU AS tariff_type,
            COUNT(DISTINCT LCLid) AS total_households,
            ROUND(AVG(energy_sum), 3) AS avg_daily_energy_kwh,
            ROUND(AVG(energy_max), 3) AS avg_peak_energy_kwh
        FROM silver_data
        WHERE stdorToU IS NOT NULL
        GROUP BY stdorToU
    """)
    tariff_df.write.mode("overwrite").parquet(f"{s3_bucket}/gold/tariff_analysis/")

    print("--- 2. HOLIDAY ANALYSIS ---")
    holiday_df = spark.sql("""
        SELECT 
            is_holiday,
            COUNT(DISTINCT day) AS total_days,
            ROUND(AVG(energy_sum), 3) AS avg_daily_consumption_kwh
        FROM silver_data
        GROUP BY is_holiday
    """)
    holiday_df.write.mode("overwrite").parquet(f"{s3_bucket}/gold/holiday_analysis/")

    print("--- 3. WEATHER IMPACT ANALYSIS ---")
    weather_df = spark.sql("""
        SELECT 
            CASE 
                WHEN temperatureMax < 10 THEN 'Cold (<10 C)'
                WHEN temperatureMax BETWEEN 10 AND 20 THEN 'Moderate (10-20 C)'
                ELSE 'Warm (>20 C)'
            END AS temp_category,
            ROUND(AVG(energy_sum), 3) AS avg_energy_kwh,
            ROUND(AVG(temperatureMax), 2) AS avg_temp
        FROM silver_data
        WHERE temperatureMax IS NOT NULL
        GROUP BY 1
    """)
    weather_df.write.mode("overwrite").parquet(f"{s3_bucket}/gold/weather_analysis/")

    print("--- 4. ACORN GROUP ANALYSIS ---")
    acorn_df = spark.sql("""
        SELECT 
            Acorn_grouped AS acorn_category,
            COUNT(DISTINCT LCLid) AS total_households,
            ROUND(AVG(energy_sum), 3) AS avg_daily_energy_kwh
        FROM silver_data
        WHERE Acorn_grouped IS NOT NULL 
          AND Acorn_grouped != 'ACORN-'
        GROUP BY Acorn_grouped
    """)
    acorn_df.write.mode("overwrite").parquet(f"{s3_bucket}/gold/acorn_analysis/")

    print("--- GOLD LAYER COMPLETED SUCCESSFULLY ---")

except Exception as e:
    print("!!! GOLD SCRIPT CRASHED !!!")
    print(str(e))
    sys.exit(1)

spark.stop()