
# CloudFlow – Cloud-Based Data Warehouse & Automated ETL Pipeline

CloudFlow is an end-to-end data engineering project built using the **Olist Brazilian E-Commerce Public Dataset**.

The project focuses on developing an automated ETL pipeline that extracts raw data, cleans and transforms it, and organizes it into analytics-ready data warehouse tables.

The objective is to demonstrate practical skills in data engineering, data modelling, data quality, cloud data warehousing and business intelligence.

## Project Objectives

- Build a structured ETL pipeline using Python.
- Implement a layered data architecture (Raw, Bronze, Silver and Gold).
- Clean and transform multiple related datasets.
- Design fact and dimension tables using dimensional modelling.
- Implement data quality checks and referential integrity validation.
- Integrate Google Cloud Storage and BigQuery.
- Automate workflows using Apache Airflow.
- Develop business intelligence dashboards using Power BI.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development |
| Pandas | Data cleaning and transformation |
| PyArrow | Parquet file processing |
| Git and GitHub | Version control |
| Google Cloud Storage | Cloud data storage (planned) |
| Google BigQuery | Cloud data warehouse (planned) |
| Apache Airflow | Workflow orchestration (planned) |
| Power BI | Business intelligence (planned) |

## Architecture

CloudFlow follows a four-layer data architecture:

1. **Raw Layer:** Original Olist CSV files are preserved without modification.
2. **Bronze Layer:** Source CSV files are converted into Parquet format.
3. **Silver Layer:** Data is cleaned, standardized, validated and transformed.
4. **Gold Layer:** Analytics-ready fact, dimension and bridge tables are created.

### Current Pipeline

```text
Olist CSV Datasets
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
 (Cleaned Parquet)
        |
        v
    Gold Layer
        |
        +---- Dimension Tables
        |
        +---- Fact Tables
        |
        +---- Bridge Table
```

Google Cloud Storage, BigQuery, Airflow and Power BI will be integrated in subsequent development stages.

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

## Gold Data Warehouse

The Gold layer currently contains 10 tables.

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

Data quality is a key part of CloudFlow.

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
- No duplicate or missing table keys.
- No invalid fact-to-dimension relationships.
- No invalid geolocation bridge relationships.

## Project Structure

```text
CloudFlow/
|
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│       ├── facts/
│       ├── dimensions/
│       └── bridges/
|
├── notebooks/
|
├── src/
│   ├── ingestion/
│   ├── transformation/
│   ├── warehouse/
│   └── utils/
|
├── sql/
│   ├── staging/
│   ├── transformations/
│   └── marts/
|
├── dags/
├── tests/
├── logs/
├── docs/
|
├── README.md
├── requirements.txt
└── .gitignore
```

## Development Roadmap

- [x] Source dataset profiling and investigation
- [x] Warehouse schema and relationship design
- [x] Bronze layer ingestion
- [x] Silver layer cleaning and transformation
- [x] Gold dimension tables
- [x] Gold fact tables
- [x] Gold bridge table
- [x] Gold layer validation
- [ ] Finalize technical documentation
- [ ] Integrate Google Cloud Storage
- [ ] Load warehouse tables into BigQuery
- [ ] Develop analytical SQL transformations
- [ ] Automate workflows using Apache Airflow
- [ ] Build Power BI dashboards
- [ ] Implement additional monitoring and testing

## Project Status

**Current status:** Local Raw, Bronze, Silver and Gold layers implemented and validated.

**Next milestone:** Google Cloud Storage and BigQuery integration.

---

*CloudFlow – Building reliable data pipelines and analytics-ready data warehouses.*
