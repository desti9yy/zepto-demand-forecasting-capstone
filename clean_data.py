"""Part A1: clean the raw daily sales data.

Reads data/raw_daily_sales.csv, applies the five cleaning rules from the
brief in order, prints the row count and distinct SKU count before and
after each rule, and saves data/clean_daily_sales.csv.
"""

import numpy as np
import pandas as pd


def report(df, label):
    """Print row count and distinct SKU count for a step."""
    print(f"{label}: rows={len(df)}, distinct_sku={df['sku_id'].nunique()}")


def main():
    df = pd.read_csv("data/raw_daily_sales.csv")
    report(df, "raw")

    # Rule 1: drop exact duplicate rows.
    df = df.drop_duplicates()
    report(df, "rule 1 drop duplicates")

    # Rule 2: strip spaces from sku_id and make it uppercase,
    # so ' sku007 ' and 'SKU007' become the same product.
    df["sku_id"] = df["sku_id"].str.strip().str.upper()
    report(df, "rule 2 strip + upper sku_id")

    # Rule 3: selling_price is text like '₹560' or 'Rs. 560'.
    # Keep only the digits and store as a whole number, price_inr.
    df["price_inr"] = (
        df["selling_price"].str.replace(r"[^0-9]", "", regex=True).astype(int)
    )
    report(df, "rule 3 price_inr")

    # Rule 4: units_sold above 1000 is an entry error, set it blank.
    errors = (df["units_sold"] > 1000).sum()
    df.loc[df["units_sold"] > 1000, "units_sold"] = np.nan
    print(f"rule 4 blanked {errors} values above 1000")
    report(df, "rule 4 blank entry errors")

    # Rule 5: blank units_sold stays blank, never zero.
    # Blank means 'unknown', zero would mean 'nothing sold'.
    print(f"rule 5 blank units_sold kept blank: {df['units_sold'].isna().sum()}")
    report(df, "rule 5 keep blanks")

    clean = df[["sale_date", "sku_id", "units_sold", "price_inr"]]
    clean.to_csv("data/clean_daily_sales.csv", index=False)
    print(f"saved data/clean_daily_sales.csv: rows={len(clean)}")


if __name__ == "__main__":
    main()
