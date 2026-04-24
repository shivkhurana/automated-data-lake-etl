import os
from pathlib import Path
import random
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR

random.seed(42)
np.random.seed(42)

CUSTOMER_COUNT = 5000
REGION_COUNT = 50
SALES_COUNT = 25000

CUSTOMER_SEGMENTS = ["Retail", "Wholesale", "Enterprise", "SMB", "Public Sector"]
PRODUCT_CATEGORIES = ["Widget", "Gadget", "Device", "Service", "Subscription"]
REGION_NAMES = ["North America", "Europe", "Asia Pacific", "Latin America", "Middle East"]
COUNTRIES = ["USA", "Canada", "UK", "Germany", "France", "Australia", "India", "Brazil", "Mexico"]


def make_dirty_string(value):
    if pd.isna(value):
        return np.nan
    value = str(value)
    if random.random() < 0.15:
        value = value.upper() if random.random() < 0.5 else value.lower()
    if random.random() < 0.25:
        value = f" {value} "
    if random.random() < 0.1:
        value = value.replace("e", "3").replace("a", "@").replace("o", "0")
    return value


def generate_customers():
    customer_ids = [f"C{str(i).zfill(5)}" for i in range(1, CUSTOMER_COUNT + 1)]
    names = [f"{first} {last}" for first, last in zip(
        np.random.choice(["Alex", "Taylor", "Jordan", "Sam", "Chris", "Pat", "Morgan", "Jamie"], CUSTOMER_COUNT),
        np.random.choice(["Smith", "Johnson", "Lee", "Brown", "Garcia", "Martinez", "Davis", "Clark"], CUSTOMER_COUNT)
    )]

    signups = pd.to_datetime(
        np.random.choice(pd.date_range("2018-01-01", "2024-03-31", freq="D"), CUSTOMER_COUNT)
    )
    segments = np.random.choice(CUSTOMER_SEGMENTS, CUSTOMER_COUNT)
    emails = [f"{name.split()[0].lower()}.{name.split()[1].lower()}@example.com" for name in names]
    addresses = [
        f"{random.randint(100, 9999)} {random.choice(["Main", "Oak", "Pine", "Market", "Cedar"])} St, {random.choice(COUNTRIES)}"
        for _ in range(CUSTOMER_COUNT)
    ]

    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "customer_name": names,
        "signup_date": signups.strftime("%Y-%m-%d"),
        "customer_segment": segments,
        "email": emails,
        "address": addresses,
    })

    customers.loc[np.random.choice(customers.index, size=round(CUSTOMER_COUNT * 0.08), replace=False), "email"] = np.nan
    customers.loc[np.random.choice(customers.index, size=round(CUSTOMER_COUNT * 0.05), replace=False), "address"] = np.nan
    customers.loc[np.random.choice(customers.index, size=round(CUSTOMER_COUNT * 0.04), replace=False), "customer_name"] = customers["customer_name"].str.lower()
    customers["customer_name"] = customers["customer_name"].apply(make_dirty_string)
    customers["email"] = customers["email"].apply(make_dirty_string)
    customers["address"] = customers["address"].apply(make_dirty_string)

    duplicates = customers.sample(n=round(CUSTOMER_COUNT * 0.04), replace=False)
    customers = pd.concat([customers, duplicates], ignore_index=True)
    customers = customers.sample(frac=1, random_state=42).reset_index(drop=True)
    return customers


def generate_regions():
    region_ids = [f"R{str(i).zfill(3)}" for i in range(1, REGION_COUNT + 1)]
    names = [random.choice(REGION_NAMES) for _ in range(REGION_COUNT)]
    countries = np.random.choice(COUNTRIES, REGION_COUNT)
    managers = [f"{random.choice(["Taylor", "Jordan", "Alex", "Morgan", "Jamie"]) } {random.choice(["Lee", "Smith", "Chen", "Patel", "Kim"])}" for _ in range(REGION_COUNT)]

    regions = pd.DataFrame({
        "region_id": region_ids,
        "region_name": names,
        "country": countries,
        "region_manager": managers,
    })

    regions.loc[np.random.choice(regions.index, size=round(REGION_COUNT * 0.12), replace=False), "region_manager"] = np.nan
    regions["region_name"] = regions["region_name"].apply(make_dirty_string)
    regions["country"] = regions["country"].apply(make_dirty_string)
    regions["region_manager"] = regions["region_manager"].apply(make_dirty_string)

    duplicated = regions.sample(n=round(REGION_COUNT * 0.1), replace=False)
    regions = pd.concat([regions, duplicated], ignore_index=True)
    regions = regions.sample(frac=1, random_state=42).reset_index(drop=True)
    return regions


def generate_sales(customers, regions):
    sale_ids = [f"S{str(i).zfill(6)}" for i in range(1, SALES_COUNT + 1)]
    customer_ids = np.random.choice(customers["customer_id"], SALES_COUNT)
    region_ids = np.random.choice(regions["region_id"], SALES_COUNT)
    products = np.random.choice(PRODUCT_CATEGORIES, SALES_COUNT)
    sale_dates = np.random.choice(pd.date_range("2023-01-01", "2024-03-31", freq="D"), SALES_COUNT)

    revenue = np.round(np.random.uniform(100, 20000, SALES_COUNT), 2)
    cost = np.round(revenue * np.random.uniform(0.4, 0.95, SALES_COUNT), 2)
    quantity = np.random.randint(1, 25, SALES_COUNT)
    discounts = np.round(np.random.choice([0, 0.05, 0.1, 0.15, 0.2], SALES_COUNT, p=[0.6, 0.15, 0.15, 0.07, 0.03]), 2)

    # Introduce messy date formats and errant strings
    dates_dirty = []
    for d in sale_dates:
        fmt = random.choice(["%Y/%m/%d", "%m-%d-%Y", "%d.%m.%Y", "%b %d %Y", "%Y-%m-%d"])
        dates_dirty.append(d.strftime(fmt))

    sales = pd.DataFrame({
        "sale_id": sale_ids,
        "customer_id": customer_ids,
        "region_id": region_ids,
        "product_name": products,
        "sale_date": dates_dirty,
        "revenue": revenue,
        "cost": cost,
        "quantity": quantity,
        "discount_rate": discounts,
    })

    sales.loc[np.random.choice(sales.index, size=round(SALES_COUNT * 0.06), replace=False), "region_id"] = np.nan
    sales.loc[np.random.choice(sales.index, size=round(SALES_COUNT * 0.05), replace=False), "revenue"] = np.nan
    sales.loc[np.random.choice(sales.index, size=round(SALES_COUNT * 0.04), replace=False), "cost"] = np.nan
    sales.loc[np.random.choice(sales.index, size=round(SALES_COUNT * 0.02), replace=False), "product_name"] = np.nan

    sales["product_name"] = sales["product_name"].apply(lambda x: make_dirty_string(x) if pd.notna(x) else x)
    sales.loc[np.random.choice(sales.index, size=round(SALES_COUNT * 0.08), replace=False), "sale_date"] = sales.loc[np.random.choice(sales.index, size=round(SALES_COUNT * 0.08), replace=False), "sale_date"].apply(lambda x: f" {x} ")

    duplicates = sales.sample(n=round(SALES_COUNT * 0.03), replace=False)
    sales = pd.concat([sales, duplicates], ignore_index=True)
    sales = sales.sample(frac=1, random_state=42).reset_index(drop=True)
    return sales


def write_outputs(customers, regions, sales):
    customers.to_csv(OUTPUT_DIR / "customers_messy.csv", index=False)
    regions.to_csv(OUTPUT_DIR / "regions_messy.csv", index=False)
    sales.to_csv(OUTPUT_DIR / "sales_messy.csv", index=False)
    print("Generated messy files:")
    print(f" - {OUTPUT_DIR / 'customers_messy.csv'}")
    print(f" - {OUTPUT_DIR / 'regions_messy.csv'}")
    print(f" - {OUTPUT_DIR / 'sales_messy.csv'}")


if __name__ == "__main__":
    customers = generate_customers()
    regions = generate_regions()
    sales = generate_sales(customers, regions)
    write_outputs(customers, regions, sales)
