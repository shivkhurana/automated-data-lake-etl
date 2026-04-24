import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SOURCE_FILES = {
    "sales": BASE_DIR / "sales_messy.csv",
    "customers": BASE_DIR / "customers_messy.csv",
    "regions": BASE_DIR / "regions_messy.csv",
}
OUTPUT_FILE = BASE_DIR / "cleaned_global_sales.csv"


def read_messy_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing input file: {path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False, na_values=["", "null", "NULL", "NaN", "nan"])


def standardize_text(series: pd.Series) -> pd.Series:
    return series.fillna("").astype(str).str.strip().replace({"nan": ""}).replace({"None": ""})


def parse_dates(series: pd.Series, default_format: str = "%Y-%m-%d") -> pd.Series:
    dates = pd.to_datetime(series.str.strip(), errors="coerce", infer_datetime_format=True)
    fallback = pd.to_datetime(series.str.strip(), errors="coerce", format=default_format)
    dates = dates.fillna(fallback)
    return dates.dt.strftime("%Y-%m-%d").fillna("1970-01-01")


def clean_customers(customers: pd.DataFrame) -> pd.DataFrame:
    customers = customers.copy()
    customers["customer_id"] = standardize_text(customers["customer_id"])
    customers["customer_name"] = standardize_text(customers["customer_name"]).str.title()
    customers["signup_date"] = parse_dates(customers["signup_date"])
    customers["customer_segment"] = standardize_text(customers["customer_segment"]).replace({"": "Unknown"}).str.title()
    customers["email"] = standardize_text(customers["email"]).str.lower().replace({"": "unknown@example.com"})
    customers["address"] = standardize_text(customers["address"]).replace({"": "Unknown address"})
    customers = customers.drop_duplicates(subset=["customer_id"], keep="first")
    return customers


def clean_regions(regions: pd.DataFrame) -> pd.DataFrame:
    regions = regions.copy()
    regions["region_id"] = standardize_text(regions["region_id"])
    regions["region_name"] = standardize_text(regions["region_name"]).str.title()
    regions["country"] = standardize_text(regions["country"]).str.title().replace({"": "Unknown"})
    regions["region_manager"] = standardize_text(regions["region_manager"]).replace({"": "TBD"}).str.title()
    regions = regions.drop_duplicates(subset=["region_id"], keep="first")
    return regions


def clean_sales(sales: pd.DataFrame) -> pd.DataFrame:
    sales = sales.copy()
    sales["sale_id"] = standardize_text(sales["sale_id"])
    sales["customer_id"] = standardize_text(sales["customer_id"])
    sales["region_id"] = standardize_text(sales["region_id"])
    sales["product_name"] = standardize_text(sales["product_name"]).replace({"": "Unknown Product"}).str.title()
    sales["sale_date"] = parse_dates(sales["sale_date"])

    for col in ["revenue", "cost", "discount_rate"]:
        sales[col] = pd.to_numeric(sales[col], errors="coerce")

    sales["quantity"] = pd.to_numeric(sales["quantity"], errors="coerce").fillna(1).astype(int)
    sales["revenue"] = sales["revenue"].fillna(sales["revenue"].median()).round(2)
    sales["cost"] = sales["cost"].fillna((sales["revenue"] * 0.65).round(2)).round(2)
    sales["discount_rate"] = sales["discount_rate"].fillna(0.0).clip(lower=0, upper=1)

    sales = sales.dropna(subset=["sale_id", "customer_id", "region_id"])
    sales = sales.drop_duplicates(subset=["sale_id"], keep="first")
    return sales


def enrich_and_merge(sales: pd.DataFrame, customers: pd.DataFrame, regions: pd.DataFrame) -> pd.DataFrame:
    merged = sales.merge(customers, how="left", on="customer_id", suffixes=("", "_cust"))
    merged = merged.merge(regions, how="left", on="region_id", suffixes=("", "_reg"))
    merged["customer_name"] = merged["customer_name"].fillna("Unknown Customer")
    merged["customer_segment"] = merged["customer_segment"].fillna("Unknown")
    merged["email"] = merged["email"].fillna("unknown@example.com")
    merged["address"] = merged["address"].fillna("Unknown address")
    merged["region_name"] = merged["region_name"].fillna("Unknown Region")
    merged["country"] = merged["country"].fillna("Unknown")
    merged["region_manager"] = merged["region_manager"].fillna("TBD")
    merged["profit_margin"] = np.where(
        merged["revenue"] > 0,
        ((merged["revenue"] - merged["cost"]) / merged["revenue"]).round(4),
        0.0,
    )
    merged["profit_margin"] = merged["profit_margin"].clip(lower=-1.0, upper=1.0)

    ordered_columns = [
        "sale_id",
        "sale_date",
        "customer_id",
        "customer_name",
        "customer_segment",
        "email",
        "address",
        "region_id",
        "region_name",
        "country",
        "region_manager",
        "product_name",
        "quantity",
        "revenue",
        "cost",
        "discount_rate",
        "profit_margin",
    ]
    return merged[ordered_columns]


def run_etl():
    sales = read_messy_csv(SOURCE_FILES["sales"])
    customers = read_messy_csv(SOURCE_FILES["customers"])
    regions = read_messy_csv(SOURCE_FILES["regions"])

    sales_clean = clean_sales(sales)
    customers_clean = clean_customers(customers)
    regions_clean = clean_regions(regions)

    final_df = enrich_and_merge(sales_clean, customers_clean, regions_clean)
    final_df.to_csv(OUTPUT_FILE, index=False)

    print(f"ETL complete. Clean data saved to: {OUTPUT_FILE}")
    print(f"Rows written: {len(final_df)}")


if __name__ == "__main__":
    run_etl()
