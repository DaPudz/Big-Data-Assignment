import pandas as pd
import numpy as np
import time
import os
import psutil

def get_memory_usage_mb():
    """Returns the peak memory usage of the current Python process in MB."""
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

def run_pandas_pipeline():
    print("==================================================")
    print("       STARTING LOCAL PANDAS BENCHMARK RUN        ")
    print("==================================================")
    
    start_time = time.time()
    
    # This automatically finds the folder your script is in so it never gets lost!
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    bronze_dir = f"{base_dir}/bronze"
    silver_dir = f"{base_dir}/silver"
    gold_dir = f"{base_dir}/gold"
    
    # Ensure output folders exist
    os.makedirs(f"{silver_dir}/enriched_daily_data", exist_ok=True)
    os.makedirs(f"{gold_dir}/tariff_analysis", exist_ok=True)
    os.makedirs(f"{gold_dir}/holiday_analysis", exist_ok=True)
    os.makedirs(f"{gold_dir}/weather_analysis", exist_ok=True)
    os.makedirs(f"{gold_dir}/acorn_analysis", exist_ok=True)

    try:
        # --------------------------------------------------
        # 1. BRONZE LAYER: INGESTION
        # --------------------------------------------------
        print("\n[1/4] Loading Bronze Datasets...")
        t0 = time.time()
        
        daily_df = pd.read_csv(f"{bronze_dir}/daily_dataset.csv")
        house_df = pd.read_csv(f"{bronze_dir}/informations_households.csv")
        weather_df = pd.read_csv(f"{bronze_dir}/weather_daily_darksky.csv")
        holidays_df = pd.read_csv(f"{bronze_dir}/uk_bank_holidays.csv")
        
        print(f" -> Raw datasets loaded in {time.time() - t0:.2f} seconds.")
        print(f" -> Current RAM Usage: {get_memory_usage_mb():.2f} MB")

        # --------------------------------------------------
        # 2. SILVER LAYER: CLEANING & INTEGRATION
        # --------------------------------------------------
        print("\n[2/4] Executing Silver Cleaning & Joins...")
        t1 = time.time()
        
        # Date Type Formatting
        daily_df['day'] = pd.to_datetime(daily_df['day']).dt.date
        weather_df['weather_date'] = pd.to_datetime(weather_df['time']).dt.date
        weather_df = weather_df.drop(columns=['time'])
        
        holidays_df['holiday_date'] = pd.to_datetime(holidays_df['Bank holidays']).dt.date
        holidays_df = holidays_df.drop(columns=['Bank holidays'])

        # Joins (Merging DataFrames)
        silver_df = daily_df.merge(house_df, on='LCLid', how='inner')
        silver_df = silver_df.merge(weather_df, left_on='day', right_on='weather_date', how='left')
        silver_df = silver_df.merge(holidays_df, left_on='day', right_on='holiday_date', how='left')

        # Feature Engineering: Holiday Flag
        silver_df['is_holiday'] = silver_df['holiday_date'].notna()

        # Save Enriched Data to Parquet
        silver_output_path = f"{silver_dir}/enriched_daily_data/enriched_daily.parquet"
        silver_df.to_parquet(silver_output_path, engine='pyarrow', compression='snappy')
        
        print(f" -> Silver layer joined and saved in {time.time() - t1:.2f} seconds.")
        print(f" -> Enriched Rows Count: {len(silver_df):,}")
        print(f" -> Current RAM Usage: {get_memory_usage_mb():.2f} MB")

        # --------------------------------------------------
        # 3. GOLD LAYER: AGGREGATION ANALYTICS
        # --------------------------------------------------
        print("\n[3/4] Generating Gold Analytical Aggregations...")
        t2 = time.time()

        # Query 1: Tariff Analysis
        tariff_df = silver_df.dropna(subset=['stdorToU']).groupby('stdorToU').agg(
            total_households=('LCLid', 'nunique'),
            avg_daily_energy_kwh=('energy_sum', lambda x: round(x.mean(), 3)),
            avg_peak_energy_kwh=('energy_max', lambda x: round(x.mean(), 3))
        ).reset_index()
        tariff_df.to_parquet(f"{gold_dir}/tariff_analysis/tariff_analysis.parquet", engine='pyarrow')

        # Query 2: Holiday Analysis
        holiday_df = silver_df.groupby('is_holiday').agg(
            total_days=('day', 'nunique'),
            avg_daily_consumption_kwh=('energy_sum', lambda x: round(x.mean(), 3))
        ).reset_index()
        holiday_df.to_parquet(f"{gold_dir}/holiday_analysis/holiday_analysis.parquet", engine='pyarrow')

        # Query 3: Weather Analysis
        conditions = [
            (silver_df['temperatureMax'] < 10),
            (silver_df['temperatureMax'] >= 10) & (silver_df['temperatureMax'] <= 20),
            (silver_df['temperatureMax'] > 20)
        ]
        choices = ['Cold (<10 C)', 'Moderate (10-20 C)', 'Warm (>20 C)']
        silver_df['temp_category'] = np.select(conditions, choices, default='Unknown')

        weather_df_agg = silver_df.dropna(subset=['temperatureMax']).groupby('temp_category').agg(
            avg_energy_kwh=('energy_sum', lambda x: round(x.mean(), 3)),
            avg_temp=('temperatureMax', lambda x: round(x.mean(), 2))
        ).reset_index()
        weather_df_agg.to_parquet(f"{gold_dir}/weather_analysis/weather_analysis.parquet", engine='pyarrow')
        
        # Query 4: ACORN Group Analysis
        clean_acorn = silver_df[silver_df['Acorn_grouped'].notna() & (silver_df['Acorn_grouped'] != 'ACORN-')]
        
        acorn_analysis_df = clean_acorn.groupby('Acorn_grouped').agg(
            total_households=('LCLid', 'nunique'),
            avg_daily_energy_kwh=('energy_sum', lambda x: round(x.mean(), 3))
        ).reset_index()
        acorn_analysis_df.to_parquet(f"{gold_dir}/acorn_analysis/acorn_analysis.parquet", engine='pyarrow')

        print(f" -> Gold layer aggregations finished in {time.time() - t2:.2f} seconds.")

        # --------------------------------------------------
        # 4. FINAL BENCHMARKING SUMMARY
        # --------------------------------------------------
        total_runtime = time.time() - start_time
        peak_memory = get_memory_usage_mb()

        print("\n==================================================")
        print("         BENCHMARK EXECUTION SUCCESSFUL           ")
        print("==================================================")
        print(f" Total Execution Time : {total_runtime:.2f} seconds")
        print(f" Peak Memory Utilization : {peak_memory:.2f} MB")
        print("==================================================")

    except Exception as e:
        print(f"\n[ERROR] Pipeline failed: {str(e)}")

if __name__ == "__main__":
    run_pandas_pipeline()