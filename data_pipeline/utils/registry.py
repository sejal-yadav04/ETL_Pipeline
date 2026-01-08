# -*- coding: utf-8 -*-
"""registry.py

Registry for client configurations, including database credentials, data processing settings, and table configurations.
"""

import os
from dotenv import load_dotenv

load_dotenv()  # reads .env

client_registry = {
    "pharma_sales": {
        "database_prod": {
            "name": "pharma_sales_prod",
            "user": "avnadmin",
            
            "host": "pg-15f03855-testproject01.d.aivencloud.com",
            "port": 18429
        },
        "database_dev": {
            "name": "training_dev",
            "user": "avnadmin",
            
            "host": "pg-15f03855-testproject01.d.aivencloud.com",
            "port": 18429
        },
        "input_file": "Pharma_Sales_Database_Dirty.xlsx",
        "clean_data": "Pharma_Sales_Database_Cleaned.xlsx",
        "raw_data": "Pharma_Sales_Database_Dirty.xlsx",
        "fe_data": "Pharma_Sales_Database_Engineered.xlsx",
        "unique_key": "transaction_id",
        "date_columns": ["date"],
        "float_columns": ["quantity", "unit_price", "cost", "sales_amount", "profit", "profit_margin", "total_sales", "avg_order_size", "total_sales_rep", "avg_sales_rep"],
        "string_columns": ["customer_name", "region", "product_name", "sales_rep_name", "manager_name", "product_category", "product_subcategory", "product_type"],
        "sales_calculation": {
            "quantity_col": "quantity",
            "price_col": "unit_price",
            "sales_col": "sales_amount"
        },
        "db_table": "pharma_sales_mock_data",
        "data_source": "file",  # Options: "file" or "database"
        # Additional configurations for feature engineering, EDA, and visualization omitted for brevity
    }
}

def get_client_config(client_name):
    """Retrieve client configuration."""
    return client_registry.get(client_name, None)

def is_running_on_render():
    """Check if running in a Render environment."""
    return os.getenv("RENDER") is not None

def get_db_config(client_name):
    """Retrieve database configuration for the specified client."""
    client_config = get_client_config(client_name)
    if not client_config:
        return None
    db_config = client_config.get("database_dev", {})
    if is_running_on_render():
        db_config = client_config.get("database_prod", {})
    return db_config
    