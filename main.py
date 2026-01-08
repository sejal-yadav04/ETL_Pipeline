import pandas as pd
import logging
from data_pipeline.utils.registry import get_client_config


# --------------------------------------------------
# Logging
# --------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='etl_process.log'
)
logger = logging.getLogger(__name__)


# --------------------------------------------------
# Missing-value and transformation helpers
# --------------------------------------------------
def generate_missing_value_rules(client_config):
    missing_value_rules = {}
    for col in client_config.get("string_columns", []):
        missing_value_rules[col] = "Unknown"
    for col in client_config.get("float_columns", []):
        missing_value_rules[col] = 0
    for col in client_config.get("date_columns", []):
        missing_value_rules[col] = "drop"
    return missing_value_rules


def handle_missing_values(df, missing_value_rules):
    logger.info("Handling missing values")
    missing_values = df.isnull().sum()
    logger.info("Missing values per column:\n%s", missing_values)

    for col, fill_value in missing_value_rules.items():
        if col in df.columns:
            if fill_value == "drop":
                df = df.dropna(subset=[col])
            else:
                df[col] = df[col].replace("", fill_value).fillna(fill_value)

    logger.info("Missing values handled. New shape: %s", df.shape)
    return df


def remove_duplicates(df, unique_key):
    logger.info("Checking for duplicate transactions based on %s", unique_key)
    initial_rows = df.shape[0]
    df = df.drop_duplicates(subset=[unique_key], keep="first")
    logger.info("Removed %d duplicate rows. New shape: %s",
                initial_rows - df.shape[0], df.shape)
    return df


def standardize_dates(df, date_columns):
    logger.info("Standardizing date formats for columns: %s", date_columns)

    def parse_date(date_str):
        if not isinstance(date_str, str):
            return pd.NaT
        for fmt in ["%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"]:
            try:
                return pd.to_datetime(date_str, format=fmt)
            except ValueError:
                continue
        logger.warning("Unparseable date: %s", date_str)
        return pd.NaT

    for col in date_columns:
        if col in df.columns:
            df[col] = df[col].apply(parse_date)
            df = df.dropna(subset=[col])
            df[col] = df[col].dt.strftime("%Y-%m-%d")

    logger.info("Date formats standardized to YYYY-MM-DD")
    return df


def convert_numeric_columns(df, numeric_columns):
    logger.info("Converting numeric columns: %s", numeric_columns)
    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    logger.info("Numeric columns converted")
    return df


def clean_string_columns(df, string_columns):
    logger.info("Cleaning string columns: %s", string_columns)
    for col in string_columns:
        if col in df.columns:
            df[col] = df[col].str.strip().str.title()
    logger.info("String columns cleaned")
    return df


def transform_main(df, client_config):
    logger.info("Starting data transformation")

    missing_value_rules = generate_missing_value_rules(client_config)
    df = handle_missing_values(df, missing_value_rules)

    unique_key = client_config.get("unique_key", "transaction_id")
    df = remove_duplicates(df, unique_key)

    date_columns = client_config.get("date_columns", [])
    df = standardize_dates(df, date_columns)

    numeric_columns = client_config.get("float_columns", [])
    df = convert_numeric_columns(df, numeric_columns)

    string_columns = client_config.get("string_columns", [])
    df = clean_string_columns(df, string_columns)

    logger.info("Data transformation completed. Final shape: %s", df.shape)
    return df
#saving the transfirmed data
def save_data(df, output_file):
    """
    Save the cleaned DataFrame to an Excel file.
    """
    try:
        logger.info("Saving cleaned data to %s", output_file)
        df.to_excel(output_file, index=False, engine='openpyxl')
        logger.info("Data cleaning complete. Saved to %s", output_file)
    except Exception as e:
        logger.error("Failed to save data to %s: %s", output_file, str(e))
        raise

# --------------------------------------------------
# Data reader
# --------------------------------------------------
def read_data(client_name, file_path):
    if not file_path:
        logger.error("Input file not specified in configuration for client: %s", client_name)
        raise ValueError("Input file not specified")

    logger.info("Reading data from %s", file_path)

    if file_path.lower().endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.lower().endswith(('.xlsx', '.xls')):
        df = pd.read_excel(file_path)
    else:
        logger.error("Unsupported file type for %s. Use .csv, .xlsx, or .xls", file_path)
        raise ValueError("Unsupported file type. Use .csv, .xlsx, or .xls")

    return df



# Example client config (if needed elsewhere)
client_config = {
    "string_columns": ["customer_name","manager_name","product_name","product_type","product_category","product_subcategory","sales_rep_name","region"],
    "float_columns": ["sales_amount", "quantity","unit_price","cost"],
    "date_columns": ["date"],
    "unique_key": "transaction_id"
}

# --------------------------------------------------
# Main
# --------------------------------------------------
def main():
    client_name = "pharma_sales"
    config = get_client_config(client_name)

    file_path = config.get("raw_data")
    output_file = config.get("clean_data")      # <-- NEW

    logger.info("Starting data extraction for client: %s", client_name)

    try:
        # Read raw data
        df = read_data(client_name, file_path)

        # Transform / clean data
        df_clean = transform_main(df, client_config)

        # Save cleaned data
        save_data(df_clean, output_file)        # <-- NEW

        print(df_clean.head())

    except Exception as e:
        logger.error("Failed to extract or process data: %s", e)
        raise



if __name__ == "__main__":
    main()
 