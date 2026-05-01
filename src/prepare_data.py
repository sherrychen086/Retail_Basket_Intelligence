"""Clean retail transaction data and generate controlled experiment subsets."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


RATIOS = (0.25, 0.50, 0.75, 1.00)


def clean_transactions(data: pd.DataFrame) -> pd.DataFrame:
    """Apply the data-quality rules used in the original notebook."""
    cleaned = data.copy()
    cleaned = cleaned[~cleaned["InvoiceNo"].astype(str).str.contains("C", na=False)]
    cleaned = cleaned[cleaned["Quantity"] > 0]
    cleaned = cleaned[cleaned["UnitPrice"] > 0]
    cleaned = cleaned.dropna(subset=["StockCode", "Description"])
    cleaned = cleaned[cleaned["StockCode"].astype(str).str.match(r"^[A-Za-z0-9]+$")]
    return cleaned.reset_index(drop=True)


def create_subsets(cleaned: pd.DataFrame, output_dir: Path, seed: int = 42) -> pd.DataFrame:
    """Create A-series transaction samples and B-series product samples."""
    rng = np.random.default_rng(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    invoices = cleaned["InvoiceNo"].unique()
    products = cleaned["StockCode"].unique()
    summary: list[dict[str, int | str]] = []

    for ratio in RATIOS:
        label = f"A{int(ratio * 100)}"
        sample_size = int(len(invoices) * ratio)
        sampled_invoices = rng.choice(invoices, size=sample_size, replace=False)
        subset = cleaned[cleaned["InvoiceNo"].isin(sampled_invoices)].copy()
        subset.to_csv(output_dir / f"subset_{label}.csv", index=False)
        summary.append(_subset_stats(label, subset))

    for ratio in RATIOS:
        label = f"B{int(ratio * 100)}"
        sample_size = int(len(products) * ratio)
        sampled_products = rng.choice(products, size=sample_size, replace=False)
        subset = cleaned[cleaned["StockCode"].isin(sampled_products)].copy()
        subset.to_csv(output_dir / f"subset_{label}.csv", index=False)
        summary.append(_subset_stats(label, subset))

    return pd.DataFrame(summary)


def _subset_stats(label: str, subset: pd.DataFrame) -> dict[str, int | str]:
    return {
        "dataset": label,
        "records": len(subset),
        "transactions": subset["InvoiceNo"].nunique(),
        "products": subset["StockCode"].nunique(),
        "customers": subset["CustomerID"].nunique(),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="dataset/data.csv", help="Path to raw CSV data.")
    parser.add_argument("--output-dir", default="dataset", help="Directory for cleaned data and subsets.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output_dir)

    data = pd.read_csv(input_path, encoding="latin-1")
    cleaned = clean_transactions(data)
    output_dir.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_dir / "prepare.csv", index=False)

    summary = create_subsets(cleaned, output_dir)
    summary.to_csv(output_dir / "subset_summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()

