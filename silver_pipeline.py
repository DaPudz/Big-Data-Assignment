from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, broadcast
import sys

print("--- STARTING SPARK SESSION ---")
spark = SparkSession.builder \
    .appName("IST3134_Silver_Pipeline") \
    .getOrCreate()

# THIS IS THE CRUCIAL LINE - IT MUST BE YOUR EXACT BUCKET
s3_bucket = "s3://bigdata-smartmeter"

try:
    print("--- READING BRONZE DATA ---")
    daily_df = spark.read.csv(f"{s3_bucket}/bronze/daily_dataset.csv", header=True, inferSchema=True)
    house_df = spark.read.csv(f"{s3_bucket}/bronze/informations_households.csv", header=True, inferSchema=True)
    weather_df = spark.read.csv(f"{s3_bucket}/bronze/weather_daily_darksky.csv", header=True, inferSchema=True)
    holidays_df = spark.read.csv(f"{s3_bucket}/bronze/uk_bank_holidays.csv", header=True, inferSchema=True)

    print("--- CLEANING DATES ---")
    daily_clean = daily_df.withColumn("day", to_date(col("day")))
    weather_clean = weather_df.withColumn("weather_date", to_date(col("time"))).drop("time")
    
    holidays_clean = holidays_df.withColumn("holiday_date", to_date(col("`Bank holidays`"))).drop("Bank holidays")

    print("--- PERFORMING JOINS ---")
    silver_df = daily_clean \
        .join(broadcast(house_df), "LCLid", "inner") \
        .join(broadcast(weather_clean), daily_clean.day == weather_clean.weather_date, "left") \
        .drop("weather_date") \
        .join(broadcast(holidays_clean), daily_clean.day == holidays_clean.holiday_date, "left")
    
    print("--- ADDING HOLIDAY FLAG ---")
    silver_df = silver_df.withColumn("is_holiday", col("holiday_date").isNotNull())

    print("--- WRITING TO SILVER PARQUET ---")
    silver_df.write.mode("overwrite").parquet(f"{s3_bucket}/silver/enriched_daily_data/")

    print("--- PIPELINE COMPLETED SUCCESSFULLY ---")

except Exception as e:
    print("!!! PYTHON SCRIPT CRASHED !!!")
    print(str(e))
    sys.exit(1)

spark.stop()