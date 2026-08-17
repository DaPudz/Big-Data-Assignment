# Cloud-Based Big Data Analysis of London Smart Meter Data

## Project Overview
This project demonstrates a comparative Big Data Analytics solution using the **Medallion Architecture** (Bronze, Silver, Gold). It analyzes 3.5 million daily electricity consumption records from London households, integrating them with weather observations, UK Bank Holidays, and ACORN demographic data.

The project evaluates the performance, scalability, and memory utilization of traditional single-node processing versus distributed cloud computing by running identical data pipelines in two environments:
1. **Local Baseline:** Single-node processing using Python and `pandas`.
2. **Cloud Cluster:** Distributed processing using Apache Spark (`PySpark`) and Spark SQL on **AWS Elastic MapReduce (EMR)** and **Amazon S3**.

## Team Members
*   **Liang Yrenn Da** (AWS EMR / S3 Infrastructure, PySpark Pipeline, Spark SQL)
*   **Vinnci Chin Wen XI** (Local pandas Pipeline, Data Preprocessing, Visualizations)

## Dataset Link
*   **Dataset Name:** Smart Meters in London
*   **Provider:** Jean Mi (Kaggle), based on the Low Carbon London project.
*   **Download URL:** [Smart Meters in London (Kaggle)](https://www.kaggle.com/datasets/jeanmidev/smart-meters-in-london)

---

## Repository Structure

### `local_python/` (Single-Node Baseline)
*   `pandas_pipeline.py`: The local baseline script for data ingestion, joins, and aggregations.
*   `read_result.py`: Utility script to read and verify output metrics.
*   `generate_chart.py`: Script to generate visualizations from the Gold layer outputs.
*   `charts/`: Directory containing the generated PNG visualizations.

### `aws_pyspark/` (Distributed Cloud Cluster)
*   `silver_pipeline.py`: The PySpark script executed on AWS EMR to clean and integrate the datasets into the Parquet Silver layer.
*   `gold_analytics.py`: The PySpark script executed on AWS EMR using Spark SQL to generate the final business metrics.

---

## Installation Guide & Prerequisites

### How to set up the Local Python Baseline
1. Ensure **Python 3.11+** is installed on your local machine.
2. Install the required Python libraries using pip:
   pip install pandas pyarrow matplotlib seaborn
3. Download the dataset from Kaggle and place the CSV files inside a local `local_python/data/bronze/` directory.

### How to set up the Cloud Cluster (AWS EMR)
1. An active **AWS Account** with permissions for S3 and EMR.
2. Create an S3 bucket (e.g., `s3://bigdata-smartmeter/`).
3. Upload the raw dataset CSV files into `s3://<your-bucket-name>/bronze/`.
4. Upload `silver_pipeline.py` and `gold_analytics.py` into `s3://<your-bucket-name>/script/`.

---

## Execution Steps

### 1. Running the Local Pipeline & Visualizations
To execute the single-node pandas baseline, view the metrics, and generate the charts, open your terminal and run these commands locally:

**Step A: Run the Data Pipeline**
cd local_python
python pandas_pipeline.py
*(This script reads from the bronze/ folder, performs the joins, creates silver/ and gold/ directories, and saves the Parquet files locally).*

**Step B: Read and Verify the Output Metrics**
python read_result.py
*(This utility script reads the newly created Parquet files in the local gold/ directory and prints the final business metrics directly to the terminal).*

**Step C: Generate the Charts**
python generate_chart.py
*(This script saves the resulting visualizations in the charts/ directory).*

### 2. Running the Cloud Pipeline (AWS EMR)
To execute the distributed PySpark pipeline in the cloud:
1. Navigate to the **AWS EMR Console** and provision a cluster (e.g., `emr-7.13.0` with 1 Primary and 2 Core nodes).
2. Once the cluster is `Waiting`, navigate to the **Steps** tab.
3. **Add Step 1 (Silver Layer):** Select "Spark application", set the location to your `silver_pipeline.py` in S3, and wait for it to complete.
4. **Add Step 2 (Gold Layer):** Select "Spark application", set the location to your `gold_analytics.py` in S3, and wait for it to complete.

*(Note: To verify the AWS outputs locally, simply download the generated Parquet files from your S3 gold/ bucket into your local `local_python/data/gold/` folder, then run `python read_result.py`).*
