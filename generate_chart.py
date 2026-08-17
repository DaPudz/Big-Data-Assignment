import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set a clean, professional visual style for the report
sns.set_theme(style="whitegrid")

# Define directories based on the script's location
base_dir = os.path.dirname(os.path.abspath(__file__))
gold_dir = f"{base_dir}/gold"
charts_dir = f"{base_dir}/charts"

# Create a folder to save the output images
os.makedirs(charts_dir, exist_ok=True)

print("Generating charts...")

# ---------------------------------------------------------
# 1. TARIFF ANALYSIS CHART
# ---------------------------------------------------------
try:
    tariff_df = pd.read_parquet(f"{gold_dir}/tariff_analysis/tariff_analysis.parquet")
    plt.figure(figsize=(8, 5))
    sns.barplot(data=tariff_df, x='stdorToU', y='avg_daily_energy_kwh', palette='Blues_d')
    plt.title('Average Daily Energy Consumption by Tariff Type', fontsize=14, pad=15)
    plt.xlabel('Tariff Type (Standard vs. Time-of-Use)', fontsize=12)
    plt.ylabel('Average Daily Energy (kWh)', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{charts_dir}/1_tariff_chart.png", dpi=300)
    plt.close()
    print(" -> Saved 1_tariff_chart.png")
except Exception as e:
    print(f"Error generating tariff chart: {e}")

# ---------------------------------------------------------
# 2. WEATHER ANALYSIS CHART
# ---------------------------------------------------------
try:
    weather_df = pd.read_parquet(f"{gold_dir}/weather_analysis/weather_analysis.parquet")
    
    # Ensure the categories are ordered from Cold to Warm
    order = ['Cold (<10 C)', 'Moderate (10-20 C)', 'Warm (>20 C)']
    
    plt.figure(figsize=(8, 5))
    sns.barplot(data=weather_df, x='temp_category', y='avg_energy_kwh', order=order, palette='coolwarm')
    plt.title('Impact of Temperature on Energy Consumption', fontsize=14, pad=15)
    plt.xlabel('Temperature Category', fontsize=12)
    plt.ylabel('Average Daily Energy (kWh)', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{charts_dir}/2_weather_chart.png", dpi=300)
    plt.close()
    print(" -> Saved 2_weather_chart.png")
except Exception as e:
    print(f"Error generating weather chart: {e}")

# ---------------------------------------------------------
# 3. ACORN ANALYSIS CHART
# ---------------------------------------------------------
try:
    acorn_df = pd.read_parquet(f"{gold_dir}/acorn_analysis/acorn_analysis.parquet")
    
    # Sort the dataframe so the highest consumption is on the left
    acorn_df = acorn_df.sort_values('avg_daily_energy_kwh', ascending=False)
    
    plt.figure(figsize=(10, 6))
    sns.barplot(data=acorn_df, x='Acorn_grouped', y='avg_daily_energy_kwh', palette='viridis')
    plt.title('Average Daily Energy Consumption by ACORN Demographic', fontsize=14, pad=15)
    plt.xlabel('ACORN Demographic Group', fontsize=12)
    plt.ylabel('Average Daily Energy (kWh)', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{charts_dir}/3_acorn_chart.png", dpi=300)
    plt.close()
    print(" -> Saved 3_acorn_chart.png")
except Exception as e:
    print(f"Error generating ACORN chart: {e}")

# ---------------------------------------------------------
# 4. HOLIDAY ANALYSIS CHART
# ---------------------------------------------------------
try:
    holiday_df = pd.read_parquet(f"{gold_dir}/holiday_analysis/holiday_analysis.parquet")
    
    # Convert the True/False boolean column into readable text for the chart
    holiday_df['Day Type'] = holiday_df['is_holiday'].map({True: 'UK Bank Holiday', False: 'Standard Day'})
    
    plt.figure(figsize=(7, 5))
    sns.barplot(data=holiday_df, x='Day Type', y='avg_daily_consumption_kwh', palette='Set2')
    
    # Zoom in on the Y-axis so the small 0.3 kWh difference is actually visible
    plt.ylim(9, 11) 
    
    plt.title('Energy Consumption: Holiday vs. Standard Day', fontsize=14, pad=15)
    plt.xlabel('Day Type', fontsize=12)
    plt.ylabel('Average Daily Energy (kWh)', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{charts_dir}/4_holiday_chart.png", dpi=300)
    plt.close()
    print(" -> Saved 4_holiday_chart.png")
except Exception as e:
    print(f"Error generating holiday chart: {e}")

print(f"\nSuccess! All presentation charts have been saved to the '{charts_dir}' folder.")