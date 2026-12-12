
from datetime import datetime, timedelta, timezone

from airflow import DAG
from airflow.operators.bash import BashOperator


# Default settings for all tasks
default_args = {
    "owner": "cloudflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


with DAG(
    dag_id="cloudflow_etl_pipeline",
    description="End-to-end Bronze, Silver and Gold ETL pipeline",
    default_args=default_args,
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    tags=["cloudflow", "etl", "data-warehouse"],
) as dag:

    # Helper to execute project scripts from the project root
    def run_script(task_id, script_path):
        return BashOperator(
            task_id=task_id,
            bash_command=f"cd /opt/airflow && python {script_path}",
        )

    # --------------------------------------------------
    # 1. BRONZE LAYER
    # --------------------------------------------------

    bronze_ingestion = run_script(
        "bronze_ingestion",
        "src/ingestion/bronze_ingestion.py",
    )

    validate_bronze = run_script(
        "validate_bronze",
        "src/ingestion/validate_bronze.py",
    )

    # --------------------------------------------------
    # 2. SILVER LAYER
    # --------------------------------------------------

    clean_category_translation = run_script(
        "clean_category_translation",
        "src/transformation/clean_category_translation.py",
    )

    clean_customers = run_script(
        "clean_customers",
        "src/transformation/clean_customers.py",
    )

    clean_geolocation = run_script(
        "clean_geolocation",
        "src/transformation/clean_geolocation.py",
    )

    clean_orders = run_script(
        "clean_orders",
        "src/transformation/clean_orders.py",
    )

    clean_order_items = run_script(
        "clean_order_items",
        "src/transformation/clean_order_items.py",
    )

    clean_payments = run_script(
        "clean_payments",
        "src/transformation/clean_payments.py",
    )

    clean_products = run_script(
        "clean_products",
        "src/transformation/clean_products.py",
    )

    clean_reviews = run_script(
        "clean_reviews",
        "src/transformation/clean_reviews.py",
    )

    clean_sellers = run_script(
        "clean_sellers",
        "src/transformation/clean_sellers.py",
    )

    validate_silver = run_script(
        "validate_silver",
        "src/transformation/validate_all_silver.py",
    )

    # --------------------------------------------------
    # 3. GOLD LAYER - DIMENSIONS
    # --------------------------------------------------

    build_dimensions = run_script(
        "build_dimensions",
        "src/warehouse/build_dimensions.py",
    )

    build_dim_geolocation = run_script(
        "build_dim_geolocation",
        "src/warehouse/build_dim_geolocation.py",
    )

    # --------------------------------------------------
    # 4. GOLD LAYER - FACT TABLES
    # --------------------------------------------------

    build_fact_orders = run_script(
        "build_fact_orders",
        "src/warehouse/build_fact_orders.py",
    )

    build_fact_order_items = run_script(
        "build_fact_order_items",
        "src/warehouse/build_fact_order_items.py",
    )

    build_fact_payments = run_script(
        "build_fact_payments",
        "src/warehouse/build_fact_payments.py",
    )

    build_fact_reviews = run_script(
        "build_fact_reviews",
        "src/warehouse/build_fact_reviews.py",
    )

    # --------------------------------------------------
    # 5. GOLD LAYER - FINAL VALIDATION
    # --------------------------------------------------

    validate_gold = run_script(
        "validate_gold",
        "src/warehouse/validate_gold.py",
    )

    # --------------------------------------------------
    # TASK DEPENDENCIES
    # --------------------------------------------------

    # Bronze
    bronze_ingestion >> validate_bronze

    # Silver cleaning sequence
    validate_bronze >> clean_category_translation
    clean_category_translation >> clean_customers
    clean_customers >> clean_geolocation
    clean_geolocation >> clean_orders
    clean_orders >> clean_order_items
    clean_order_items >> clean_payments
    clean_payments >> clean_products
    clean_products >> clean_reviews
    clean_reviews >> clean_sellers
    clean_sellers >> validate_silver

    # Gold dimensions
    validate_silver >> [build_dimensions, build_dim_geolocation]

    # Gold facts
    build_dimensions >> build_fact_orders

    build_fact_orders >> [
        build_fact_order_items,
        build_fact_payments,
        build_fact_reviews,
    ]

    # Final Gold validation
    [
        build_dim_geolocation,
        build_fact_order_items,
        build_fact_payments,
        build_fact_reviews,
    ] >> validate_gold
