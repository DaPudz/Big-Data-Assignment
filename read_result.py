import pandas as pd
import os

# This finds the directory where you saved this script (the 'data' folder)
base_dir = os.path.dirname(os.path.abspath(__file__))
gold_dir = f"{base_dir}/gold"

# This list matches the exact names of the 4 folders in your screenshot
analyses = ["tariff_analysis", "holiday_analysis", "weather_analysis", "acorn_analysis"]

# The loop automatically goes into each folder one by one
for analysis in analyses:
    file_path = f"{gold_dir}/{analysis}/{analysis}.parquet"
    
    if os.path.exists(file_path):
        df = pd.read_parquet(file_path)
        print(f"\n======================================")
        print(f"       {analysis.upper()} RESULTS       ")
        print(f"======================================")
        print(df.to_string())
    else:
        print(f"Could not find {file_path}")