"""Run FP-Growth market basket experiments on generated subsets."""

from __future__ import annotations

import argparse
import math
import time
from pathlib import Path

import pandas as pd
from mlxtend.frequent_patterns import association_rules, fpgrowth
from mlxtend.preprocessing import TransactionEncoder
from scipy.special import comb


DATASETS = ("A25", "A50", "A75", "A100", "B25", "B50", "B75", "B100")


def transaction_matrix(df: pd.DataFrame) -> pd.DataFrame:
    transactions = df.groupby("InvoiceNo")["StockCode"].apply(list).values
    encoder = TransactionEncoder()
    encoded = encoder.fit(transactions).transform(transactions)
    return pd.DataFrame(encoded, columns=encoder.columns_)


def estimate_brute_force_time(
    n_items: int,
    n_transactions: int,
    max_itemset_size: int = 3,
    operations_per_second: float = 1e7,
) -> tuple[float, int, float]:
    total_itemsets = int(sum(comb(n_items, k, exact=True) for k in range(1, max_itemset_size + 1)))
    operations = total_itemsets * n_transactions
    return operations / operations_per_second, total_itemsets, operations


def run_dataset(path: Path, min_support: float, min_confidence: float) -> dict[str, float | int | str]:
    df = pd.read_csv(path)
    dataset = path.stem.replace("subset_", "")

    prep_start = time.perf_counter()
    basket = transaction_matrix(df)
    prep_time = time.perf_counter() - prep_start

    mining_start = time.perf_counter()
    itemsets = fpgrowth(basket, min_support=min_support, use_colnames=True)
    mining_time = time.perf_counter() - mining_start

    rules_start = time.perf_counter()
    rules = association_rules(itemsets, metric="confidence", min_threshold=min_confidence)
    rules_time = time.perf_counter() - rules_start

    brute_force_time, total_itemsets, operations = estimate_brute_force_time(
        df["StockCode"].nunique(), df["InvoiceNo"].nunique()
    )
    total_time = mining_time + rules_time

    return {
        "dataset": dataset,
        "transactions": df["InvoiceNo"].nunique(),
        "products": df["StockCode"].nunique(),
        "records": len(df),
        "prep_time": prep_time,
        "fpgrowth_time": mining_time,
        "rules_time": rules_time,
        "total_fpgrowth": total_time,
        "brute_force_est": brute_force_time,
        "speedup": brute_force_time / total_time if total_time else math.nan,
        "candidate_itemsets": total_itemsets,
        "estimated_operations": operations,
        "frequent_itemsets": len(itemsets),
        "rules": len(rules),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="dataset", help="Directory containing subset CSV files.")
    parser.add_argument("--output", default="docs/results.csv", help="Where to write experiment results.")
    parser.add_argument("--min-support", type=float, default=0.01)
    parser.add_argument("--min-confidence", type=float, default=0.30)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data_dir = Path(args.data_dir)
    rows = [
        run_dataset(data_dir / f"subset_{name}.csv", args.min_support, args.min_confidence)
        for name in DATASETS
    ]
    results = pd.DataFrame(rows)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(output, index=False)
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()

