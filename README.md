# Market Basket Analysis with FP-Growth

This project turns an online retail transaction dataset into a reproducible market basket analysis workflow. It cleans raw invoice records, builds controlled experimental subsets, mines association rules with FP-Growth, and compares the observed runtime with a brute-force frequent itemset search estimate.

## Why It Matters

Retail transaction data naturally contains repeated co-purchases. Association rule mining helps discover product bundles such as:

> customers who buy `HERB MARKER PARSLEY` and `HERB MARKER ROSEMARY` are highly likely to also buy `HERB MARKER THYME`.

The project is structured as a lightweight data mining portfolio project rather than a single notebook artifact.

## Project Highlights

- Cleaned 541,909 raw transaction rows into 530,061 valid purchase records.
- Built two controlled subset groups to study the effect of transaction count and product count.
- Converted invoice-level purchases into transaction baskets.
- Mined frequent itemsets with FP-Growth using `min_support = 0.01`.
- Generated association rules using `min_confidence = 0.30`.
- Compared FP-Growth runtime with brute-force itemset enumeration up to size 3.
- Published a static result dashboard through GitHub Pages.

## Repository Structure

```text
.
├── association rule mining.ipynb   # Original exploratory notebook
├── src/
│   ├── prepare_data.py             # Data cleaning and subset generation
│   └── mine_rules.py               # FP-Growth experiment runner
├── docs/
│   └── index.html                  # GitHub Pages result dashboard
├── dataset/                        # Local data folder, CSVs are ignored by git
├── requirements.txt
└── .github/workflows/pages.yml
```

## Data

The local `dataset` folder contains the working CSV files, but large CSV files are intentionally ignored by Git to keep the GitHub repository lightweight.

Expected raw input:

```text
dataset/data.csv
```

Required columns:

```text
InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country
```

## Reproduce

Install dependencies:

```bash
pip install -r requirements.txt
```

Clean the raw data and generate experimental subsets:

```bash
python src/prepare_data.py --input dataset/data.csv --output-dir dataset
```

Run FP-Growth experiments:

```bash
python src/mine_rules.py --data-dir dataset --output docs/results.csv
```

## Key Results

| Dataset | Transactions | Products | FP-Growth Time | Frequent Itemsets | Rules | Speedup vs Brute Force |
|---|---:|---:|---:|---:|---:|---:|
| A25 | 4,987 | 3,625 | 7.144s | 1,906 | 1,931 | 554,236x |
| A50 | 9,975 | 3,775 | 14.198s | 1,958 | 2,025 | 629,925x |
| A75 | 14,964 | 3,868 | 24.116s | 2,162 | 2,234 | 598,492x |
| A100 | 19,951 | 3,916 | 28.862s | 2,024 | 2,029 | 691,856x |
| B25 | 17,174 | 979 | 2.203s | 321 | 64 | 121,931x |
| B50 | 18,745 | 1,958 | 8.227s | 781 | 429 | 285,048x |
| B75 | 19,412 | 2,937 | 16.577s | 1,326 | 1,250 | 494,455x |
| B100 | 19,951 | 3,916 | 29.166s | 2,024 | 2,029 | 684,641x |

## GitHub Pages

The result dashboard lives in `docs/index.html`. After pushing to GitHub, enable Pages using either:

- GitHub Actions workflow in `.github/workflows/pages.yml`; or
- Repository Settings -> Pages -> deploy from `/docs`.

