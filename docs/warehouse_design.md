
# CloudFlow – Data Warehouse Design

## 1. Project Overview

CloudFlow is a cloud-based data warehouse and automated ETL pipeline project built using the Olist Brazilian E-Commerce Public Dataset.

The objective is to transform raw e-commerce data into structured, reliable and analytics-ready datasets that support business intelligence and reporting.

The project follows a layered data architecture consisting of Raw, Bronze, Silver and Gold layers.

### 1.1 Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python | ETL development | Implemented |
| Pandas | Data cleaning and transformation | Implemented |
| PyArrow | Parquet processing | Implemented |
| Git | Version control | Initialized |
| Google Cloud Storage | Cloud storage | Planned |
| Google BigQuery | Cloud data warehouse | Planned |
| Apache Airflow | Workflow orchestration | Planned |
| Power BI | Business intelligence | Planned |

## 2. Data Warehouse Architecture

CloudFlow follows a four-layer architecture.

### 2.1 Raw Layer

- Stores the original Olist CSV files.
- Preserves source data without modification.
- Acts as the original reference for transformations.

### 2.2 Bronze Layer

- Converts the nine source CSV files into Parquet format.
- Preserves the original records.
- Provides a structured format for downstream processing.

### 2.3 Silver Layer

- Cleans and standardizes source datasets.
- Converts timestamps and numeric columns into appropriate data types.
- Handles exact duplicate geolocation records.
- Creates data-quality flags.
- Preserves meaningful missing values and data anomalies.

### 2.4 Gold Layer

- Contains analytics-ready fact and dimension tables.
- Implements dimensional modelling.
- Defines and validates table grains and keys.
- Supports business reporting and analytical queries.

### Current Implementation

The Raw, Bronze, Silver and Gold layers have been implemented locally.

Cloud storage, BigQuery integration and orchestration are planned for subsequent stages.

## 3. Fact Tables

The Gold layer contains four fact tables.

### 3.1 fact_orders

**Grain:** One row per order.

**Primary key:** order_id

**Purpose:**
- Analyze order volume and status.
- Track purchase and delivery timelines.
- Measure delivery performance.
- Analyze cancellations.

**Important columns:**
- order_id
- customer_id
- purchase_date_key
- order_status
- order_purchase_timestamp
- order_approved_at
- order_delivered_carrier_date
- order_delivered_customer_date
- order_estimated_delivery_date
- is_carrier_date_before_purchase
- is_delivered_date_missing

**Validation results:**
- 99,441 records.
- No duplicate order IDs.
- No missing order IDs.
- No invalid customer references.
- No invalid purchase date references.

### 3.2 fact_order_items

**Grain:** One row per item within an order.

**Primary key:** (order_id, order_item_id)

**Purpose:**
- Analyze sales and revenue.
- Measure product-level performance.
- Analyze seller performance.
- Examine freight costs.

**Important columns:**
- order_id
- order_item_id
- product_id
- seller_id
- shipping_limit_date
- price
- freight_value
- is_zero_freight

**Validation results:**
- 112,650 records.
- No duplicate composite keys.
- No invalid order references.
- No invalid product references.
- No invalid seller references.

### 3.3 fact_payments

**Grain:** One row per payment record.

**Primary key:** (order_id, payment_sequential)

**Purpose:**
- Analyze payment methods.
- Measure payment values.
- Understand instalment patterns.
- Analyze payment activity by order.

**Important columns:**
- order_id
- payment_sequential
- payment_type
- payment_installments
- payment_value
- is_zero_installments
- is_zero_payment
- is_undefined_payment_type

**Validation results:**
- 103,886 records.
- No duplicate composite keys.
- No invalid order references.
- No missing payment values.

### 3.4 fact_reviews

**Grain:** One source review record associated with an order.

**Primary key:** (order_id, review_id)

**Purpose:**
- Analyze customer satisfaction.
- Track review scores.
- Examine customer feedback.
- Compare satisfaction across orders.

**Important columns:**
- order_id
- review_id
- review_score
- review_comment_title
- review_comment_message
- review_creation_date
- review_answer_timestamp
- has_review_title
- has_review_message

**Validation results:**
- 99,224 records.
- No duplicate composite keys.
- No missing order IDs.
- No missing review IDs.
- No invalid order references.
- No invalid review scores.

**Important modelling consideration:**

The source data contains repeated review IDs associated with different orders. Therefore, review_id must not be assumed to be unique across the entire dataset.

The composite key (order_id, review_id) is used to identify review records.

## 4. Dimension Tables

The Gold layer contains five dimension tables.

### 4.1 dim_customers

**Grain:** One row per customer_id source record.

**Primary key:** customer_id

**Important columns:**
- customer_id
- customer_unique_id
- customer_zip_code_prefix
- customer_city
- customer_state

**Record count:** 99,441

### 4.2 dim_products

**Grain:** One row per product.

**Primary key:** product_id

**Important columns include:**
- product_id
- product_category_name
- product_category_name_english
- product_name_length
- product_description_length
- product_photos_qty
- product_weight_g
- product_length_cm
- product_height_cm
- product_width_cm

The table also retains relevant data-quality information.

**Transformation decisions:**
- Product category names are standardized.
- English category translations are added through a left join.
- Missing translations are retained rather than removing products.
- Missing product attributes are preserved and flagged where applicable.

**Record count:** 32,951

### 4.3 dim_sellers

**Grain:** One row per seller.

**Primary key:** seller_id

**Important columns:**
- seller_id
- seller_zip_code_prefix
- seller_city
- seller_state

**Record count:** 3,095

### 4.4 dim_date

**Grain:** One row per calendar date.

**Primary key:** date_key

**Important columns:**
- date_key
- full_date
- year
- quarter
- month
- month_name
- week
- day
- day_name
- is_weekend

The date key follows the YYYYMMDD format.

**Date coverage:**
- Start date: 2016-09-04
- End date: 2018-10-17
- Total records: 774

This dimension supports time-based analysis, including monthly trends, quarterly comparisons and day-of-week analysis.

### 4.5 dim_geolocation

**Grain:** One row per distinct geolocation observation, defined by the combination of ZIP prefix, latitude, longitude, city and state, with an additional data-quality flag.

**Primary key:** geolocation_key

**Important columns:**
- geolocation_key
- geolocation_zip_code_prefix
- geolocation_lat
- geolocation_lng
- geolocation_city
- geolocation_state
- is_outside_brazil_bounds

**Transformation decisions:**
- Exact duplicate source records are removed.
- ZIP prefixes are standardized.
- City names are standardized.
- Latitude and longitude are converted to numeric types.
- Records outside the broad Brazil coordinate bounds are flagged.
- Different coordinate and city/state observations for the same ZIP prefix are retained.

**Record count:** 738,332

The ZIP prefix is not treated as a unique geographic identifier.

### 4.6 bridge_zip_geolocation

**Grain:** One row per ZIP-prefix-to-geolocation relationship.

**Key:** (geolocation_zip_code_prefix, geolocation_key)

**Important columns:**
- geolocation_zip_code_prefix
- geolocation_key

**Purpose:**

A ZIP prefix can have multiple geolocation observations. This bridge table maps each ZIP prefix to all corresponding records in dim_geolocation.

**Validation results:**
- 738,332 relationships.
- 19,015 unique ZIP prefixes.
- No duplicate relationships.
- No invalid geolocation keys.

The bridge does not assign one arbitrary coordinate to each customer or seller. It preserves the one-to-many relationship.

## 5. Data Quality Findings

The source investigation identified the following issues:

- 261,831 exact duplicate geolocation rows.
- 775 orders without matching order-item records.
- One delivered order without a matching payment record.
- 768 orders without matching review records.
- 789 repeated review IDs.
- 547 orders associated with multiple distinct review IDs.
- Missing delivery timestamps and optional review comments.
- Multiple geolocation records associated with the same ZIP prefix.

### 5.1 Data Quality Handling

The following decisions were implemented:

1. Exact duplicate geolocation records were removed in Silver.
2. Missing timestamps were preserved.
3. Delivery timestamp anomalies were flagged.
4. Missing review comments were retained.
5. Missing product attributes were preserved and flagged.
6. Undefined and zero-value payment records were retained and flagged.
7. Unmapped product categories were retained.
8. ZIP-prefix geolocation conflicts were preserved instead of being resolved through arbitrary coordinate selection.

These decisions aim to preserve source information while making data-quality issues visible to downstream users.

## 6. Modelling Principles

1. Define the grain of every table before creating it.
2. Preserve original source data.
3. Validate candidate keys before treating them as unique.
4. Avoid directly joining multiple fact tables when this can multiply records.
5. Preserve optional and missing business events.
6. Validate primary keys and foreign-key relationships.
7. Document transformation and deduplication rules.
8. Keep transformations repeatable and consistent.
9. Avoid arbitrary resolution of conflicting geographic records.

### 6.1 Fact Table Join Consideration

Fact tables can contain multiple records for the same order.

For example:
- An order can contain multiple order items.
- An order can contain multiple payment records.
- An order can contain multiple review records.

Directly joining these fact tables can multiply rows and inflate measures.

Therefore:
- Sales and freight analysis should use fact_order_items.
- Payment analysis should use fact_payments.
- Order volume and delivery analysis should use fact_orders.
- Review analysis should use fact_reviews.

When combined analysis is required, aggregate the relevant facts to a common grain or use shared dimensions carefully.

## 7. Planned Business Analytics

The Gold layer is designed to support:

- Total orders and order trends.
- Revenue and freight analysis.
- Product and category performance.
- Seller performance.
- Payment method distribution.
- Delivery delays and fulfilment performance.
- Customer review scores and satisfaction.
- Geographic sales analysis.

## 8. Gold Layer Validation Summary

The Gold validation script checks all 10 tables.

### 8.1 Row Count Validation

| Table | Expected Records |
|---|---:|
| dim_customers | 99,441 |
| dim_products | 32,951 |
| dim_sellers | 3,095 |
| dim_date | 774 |
| dim_geolocation | 738,332 |
| bridge_zip_geolocation | 738,332 |
| fact_orders | 99,441 |
| fact_order_items | 112,650 |
| fact_payments | 103,886 |
| fact_reviews | 99,224 |

### 8.2 Validation Checks

The automated validation process includes:

- Table existence checks.
- Expected row-count checks.
- Primary and composite key uniqueness.
- Missing key checks.
- Fact-to-dimension referential integrity.
- Purchase date key validation.
- Geolocation bridge key validation.
- ZIP-prefix-to-geolocation relationship validation.

**Final result: GOLD LAYER VALIDATION PASSED.**

All 10 tables passed the implemented checks.

## 9. Implementation Roadmap

### Completed

1. Source-data profiling and investigation.
2. Warehouse schema and relationship design.
3. Local Bronze ingestion.
4. Silver cleaning and transformation.
5. Gold dimension tables.
6. Gold fact tables.
7. Gold bridge table.
8. Gold layer validation.

### Planned

9. Finalize technical documentation.
10. Integrate Google Cloud Storage.
11. Load warehouse tables into BigQuery.
12. Develop analytical SQL transformations.
13. Implement incremental loading and idempotent processing.
14. Automate workflows using Apache Airflow.
15. Add monitoring, logging and failure handling.
16. Connect Power BI and build dashboards.
17. Publish the completed project on GitHub.

---

**Current implementation status:** Local Raw, Bronze, Silver and Gold layers have been built and validated.

**Next development stage:** Google Cloud Storage and BigQuery integration.
