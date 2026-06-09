# Customer Behavior Analysis

RFM-based customer segmentation and behavioral pattern analysis using Python and SQL — designed to support marketing strategy and business planning.

## Overview

Analyzes 40,000 synthetic customer transactions to segment customers using the **RFM model** (Recency, Frequency, Monetary), identify purchasing trends, and surface category preferences by segment.

## Project Structure

```
customer-behavior-analysis/
├── data/                          # Generated transaction data
├── output/                        # Analysis output CSVs
├── sql/
│   └── customer_behavior.sql      # RFM + behavioral queries
├── generate_data.py               # Synthetic data generator
├── customer_analysis.py           # Main analysis script
├── requirements.txt
└── README.md
```

## Setup & Run

```bash
pip install -r requirements.txt
python generate_data.py
python customer_analysis.py
```

## What It Does

### RFM Segmentation
Each customer is scored 1–4 on three dimensions:

| Dimension | Meaning |
|-----------|---------|
| **Recency** | Days since last purchase (lower = better) |
| **Frequency** | Number of distinct orders |
| **Monetary** | Total spend |

Combined scores map to segments:

| Segment | RFM Score | Strategy |
|---------|-----------|----------|
| Champions | 10–12 | Reward & upsell |
| Loyal Customers | 8–9 | Retain & grow |
| Potential Loyalists | 6–7 | Nurture |
| At Risk | 4–5 | Re-engage |
| Lost | 3 | Win-back campaigns |

### Analyses Produced
- RFM scores for all customers
- Segment revenue summary
- Monthly purchase trend
- Category preference by segment
- Repeat purchase rate

## SQL Highlights
- `NTILE(4)` window function for score quartiling
- CTEs for multi-step RFM calculation
- `DATEDIFF` for recency calculation
- Segment-level aggregations

## Tech Stack
- **Python**: pandas, numpy
- **SQL**: Snowflake-compatible (also PostgreSQL)
- **Segmentation**: RFM model
