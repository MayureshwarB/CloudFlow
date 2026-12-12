# CloudFlow – Cloud-Based Data Warehouse & Automated ETL Pipeline

CloudFlow is an end-to-end data engineering project built using the **Olist Brazilian E-Commerce Public Dataset**.

The project implements a layered ETL pipeline that extracts raw data, transforms and validates it, and organizes it into analytics-ready data warehouse tables. The processed data is stored in Google Cloud Storage and loaded into Google BigQuery for analytical querying and business intelligence.

The project demonstrates practical skills in Python-based ETL development, dimensional data modelling, data quality validation, cloud data warehousing, workflow orchestration and business intelligence.

## Project Objectives

- Build a structured ETL pipeline using Python.
- Implement a layered data architecture (Raw, Bronze, Silver and Gold).
- Clean and transform multiple related datasets.
- Design fact, dimension and bridge tables using dimensional modelling.
- Implement data quality checks and referential integrity validation.
- Integrate Google Cloud Storage and BigQuery.
- Orchestrate ETL workflows using Apache Airflow.
- Develop business intelligence dashboards using Power BI.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development and data processing |
| Pandas | Data cleaning and transformation |
| PyArrow | Parquet file processing |
| SQL | Analytical queries and BigQuery views |
| Google Cloud Storage | Cloud storage for processed data |
| Google BigQuery | Cloud data warehouse and analytical querying |
| Apache Airflow | ETL workflow orchestration |
| Docker | Containerized Airflow environment |
| Power BI | Business intelligence and dashboard development |
| Git and GitHub | Version control and project management |

## Architecture

CloudFlow follows a four-layer data architecture:

1. **Raw Layer:** Original Olist CSV files are preserved without modification.
2. **Bronze Layer:** Source CSV files are converted into Parquet format.
3. **Silver Layer:** Data is cleaned, standardized, validated and transformed.
4. **Gold Layer:** Analytics-ready fact, dimension and bridge tables are created.

### End-to-End Data Pipeline

```text
              Olist CSV Dataset
                      |
                      v
                  Raw Layer
                      |
                      v
                 Bronze Layer
                (Parquet Files)
                      |
                      v
                 Silver Layer
             (Cleaned & Validated)
                      |
                      v
                  Gold Layer
          (Facts, Dimensions, Bridge)
                      |
                      v
            Google Cloud Storage
                      |
                      v
               Google BigQuery
                      |
                      v
             Analytical SQL Views
                      |
                      v
                Power BI
             Business Dashboard

       Apache Airflow orchestrates
       the local Bronze → Silver → Gold
       ETL workflow.
```


## Dataset

The project uses the Olist Brazilian E-Commerce Public Dataset.

The source data contains nine CSV files covering:

- Customers
- Orders
- Order items
- Payments
- Reviews
- Products
- Sellers
- Geolocation
- Product category translations

## Data Warehouse – Gold Layer

The Gold layer contains 10 analytics-ready tables.

### Fact Tables

| Table | Grain | Records |
|---|---|---:|
| fact_orders | One row per order | 99,441 |
| fact_order_items | One row per order item | 112,650 |
| fact_payments | One row per payment record | 103,886 |
| fact_reviews | One row per review record associated with an order | 99,224 |

### Dimension Tables

| Table | Grain | Records |
|---|---|---:|
| dim_customers | One row per customer record | 99,441 |
| dim_products | One row per product | 32,951 |
| dim_sellers | One row per seller | 3,095 |
| dim_date | One row per calendar date | 774 |
| dim_geolocation | One row per distinct geolocation observation | 738,332 |

### Bridge Table

| Table | Purpose | Records |
|---|---|---:|
| bridge_zip_geolocation | Maps ZIP prefixes to their geolocation records | 738,332 |

## Data Quality and Validation

Data quality is an important part of CloudFlow.

The implementation includes:

- Duplicate detection and handling.
- Primary and composite key validation.
- Missing-value investigation.
- Foreign-key and referential integrity checks.
- Timestamp conversion and anomaly flags.
- Numeric and categorical standardization.
- Geolocation validation.
- Automated row-count and relationship checks.

### Gold Layer Validation Results

All 10 Gold tables successfully passed validation.

- Expected row counts matched.
- Table key uniqueness checks passed.
- Fact-to-dimension relationship checks passed.
- Geolocation bridge integrity checks passed.

## Cloud Storage – Google Cloud Storage

Google Cloud Storage is used to store the processed Gold-layer Parquet files.

The project uses a bucket in the `asia-south1` (Mumbai) region with the following organization:

```text
cloudflow-data/
│
├── bronze/
│
├── silver/
│
├── gold/
│   ├── dimensions/
│   ├── facts/
│   └── bridges/
│
└── archive/
```

The 10 Gold tables have been uploaded to the GCS bucket.

## Cloud Data Warehouse – Google BigQuery

Google BigQuery is used as the analytical data warehouse.

The project contains a dataset named `cloudflow_warehouse` with all 10 Gold tables loaded as native BigQuery tables.

Analytical SQL views were developed to support business reporting and analysis, including:

- `vw_order_sales`
- `vw_monthly_sales`
- `vw_payment_analysis`
- `vw_customer_analysis`
- `vw_unique_customer_analysis`
- `vw_customer_segments`
- `vw_product_analysis`
- `vw_seller_analysis`
- `vw_delivery_analysis`
- `vw_review_analysis`
- `vw_executive_summary`

These views support analysis of sales performance, customer behaviour, product categories, sellers, payments, deliveries and customer reviews.

## Workflow Orchestration – Apache Airflow

Apache Airflow is used to orchestrate the local ETL workflow.

The project uses Docker Compose to run an Airflow environment consisting of:

- Airflow Webserver
- Airflow Scheduler
- PostgreSQL metadata database

The DAG is named:

`cloudflow_etl_pipeline`

It coordinates the following processing stages:

```text
Bronze Ingestion
       |
       v
Silver Transformation
       |
       v
Gold Warehouse Generation
       |
       v
Gold Layer Validation
```

The DAG has been executed successfully, and the Gold-layer validation has passed inside the Airflow environment.

**Note:** The current DAG orchestrates local ETL scripts. Uploading files to GCS and loading tables into BigQuery remain separate manual steps.

### Running Airflow Locally

Open PowerShell and navigate to the Airflow directory:

```powershell
cd "E:\MSc DS\Projects\CloudFlow\airflow"
```

Start the services:

```powershell
docker compose up -d
```

Access the Airflow interface:

`http://localhost:8080`

Development login:

- Username: `admin`
- Password: `admin`

Stop the services when finished:

```powershell
docker compose down
```

The command stops the containers while preserving the named PostgreSQL metadata volume.

## Business Intelligence – Power BI

Power BI is used to visualize the analytical results from BigQuery.

The dashboard provides an executive overview of e-commerce performance through:

- Total Orders
- Delivered Orders
- Cancelled Orders
- Total Revenue
- Monthly Revenue Trend
- Top 10 Product Categories by Revenue

### Dashboard Preview

![CloudFlow Power BI Dashboard](docs/screenshots/powerbi_dashboard.png)

The dashboard helps communicate business performance through KPI cards and visual analysis of revenue trends and product categories.

## Project Structure

```text
CloudFlow/
│
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   ├── processed/
│   ├── sample/
│   └── gold/
│       ├── facts/
│       ├── dimensions/
│       └── bridges/
│
├── notebooks/
│
├── src/
│   ├── ingestion/
│   ├── transformation/
│   ├── warehouse/
│   └── utils/
│
├── sql/
│   ├── staging/
│   ├── transformations/
│   └── marts/
│
├── dags/
│
├── airflow/
│   ├── dags/
│   ├── logs/
│   ├── Dockerfile
│   └── docker-compose.yaml
│
├── tests/
├── logs/
│
├── docs/
│   └── screenshots/
│       └── powerbi_dashboard.png
│
├── README.md
├── requirements.txt
└── .gitignore
```

Large datasets, virtual environments, logs and sensitive configuration files are excluded from Git using `.gitignore`.

## Project Status

| Component | Status |
|---|---|
| Raw data ingestion | Completed |
| Bronze layer | Completed |
| Silver layer | Completed |
| Gold dimensional modelling | Completed |
| Data quality validation | Passed |
| Google Cloud Storage integration | Completed |
| BigQuery table loading | Completed |
| Analytical SQL views | Completed |
| Airflow orchestration | Completed |
| Power BI dashboard | Completed |
| GitHub version control | Completed |

## Future Improvements

- Implement incremental ETL processing.
- Automate GCS uploads and BigQuery loading through Airflow.
- Add advanced pipeline monitoring and alerting.
- Expand automated testing and data quality reporting.

---
