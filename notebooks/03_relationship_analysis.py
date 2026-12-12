
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

# Load datasets
customers = pd.read_csv(DATA_PATH / "olist_customers_dataset.csv")
orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
order_items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")
payments = pd.read_csv(DATA_PATH / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(DATA_PATH / "olist_order_reviews_dataset.csv")
products = pd.read_csv(DATA_PATH / "olist_products_dataset.csv")
sellers = pd.read_csv(DATA_PATH / "olist_sellers_dataset.csv")
geolocation = pd.read_csv(DATA_PATH / "olist_geolocation_dataset.csv")

print("=" * 60)
print("CLOUDFLOW - RELATIONSHIP ANALYSIS")
print("=" * 60)

# 1. Customer relationship
print("\n1. CUSTOMER ANALYSIS")
print("Customer records:", len(customers))
print("Unique customer IDs:", customers["customer_id"].nunique())
print("Unique real-world customers:", customers["customer_unique_id"].nunique())

# 2. Order relationship
print("\n2. ORDER ANALYSIS")
print("Order records:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())
print("Unique customer IDs in orders:", orders["customer_id"].nunique())

# 3. Order items relationship
print("\n3. ORDER ITEMS ANALYSIS")
print("Order item records:", len(order_items))
print("Unique orders:", order_items["order_id"].nunique())
print("Unique products:", order_items["product_id"].nunique())

# 4. Payment relationship
print("\n4. PAYMENT ANALYSIS")
print("Payment records:", len(payments))
print("Unique orders:", payments["order_id"].nunique())

# 5. Review relationship
print("\n5. REVIEW ANALYSIS")
print("Review records:", len(reviews))
print("Unique review IDs:", reviews["review_id"].nunique())
print("Unique orders:", reviews["order_id"].nunique())

# 6. Product and seller relationships
print("\n6. PRODUCT AND SELLER ANALYSIS")
print("Products:", products["product_id"].nunique())
print("Sellers:", sellers["seller_id"].nunique())

# 7. Geolocation analysis
print("\n7. GEOLOCATION ANALYSIS")
print("Total records:", len(geolocation))
print("Unique ZIP prefixes:",
      geolocation["geolocation_zip_code_prefix"].nunique())

# 8. Foreign key validation
print("\n8. FOREIGN KEY VALIDATION")

customer_check = orders["customer_id"].isin(
    customers["customer_id"]
).all()

product_check = order_items["product_id"].isin(
    products["product_id"]
).all()

seller_check = order_items["seller_id"].isin(
    sellers["seller_id"]
).all()

order_check = order_items["order_id"].isin(
    orders["order_id"]
).all()

print("Orders -> Customers:", customer_check)
print("Order Items -> Products:", product_check)
print("Order Items -> Sellers:", seller_check)
print("Order Items -> Orders:", order_check)

print("\nRelationship analysis completed!")
