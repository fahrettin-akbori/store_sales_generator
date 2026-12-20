# store_sales_generator

Plays the role of the source system for [store_sales_pipeline](https://github.com/fahrettin-akbori/store_sales_pipeline): generates daily store sales and writes them to `STORES_SOURCE.PUBLIC.SALES`.

For each day it creates:

- one new row per open store (a few with a NULL amount)
- corrections: earlier rows, up to 7 days back, with a new amount and a later `UPDATED_AT`

The stores come from the `STORES` table, and each store belongs to a row in `REGIONS`. No sales are generated before a store's `OPENED_ON` date.

The same stores, seed and date always give the same rows. Re-running a day adds no duplicates.

## Setup

1. `pip install -r requirements.txt`
2. A `[stores_dw]` section in `~/.snowflake/connections.toml` (set `SNOWFLAKE_CONNECTION` to use another one)
3. In Snowflake, run `sql/CREATE_SOURCE_TABLE.sql`, then `sql/CREATE_REGIONS_AND_STORES.sql`

## Usage

```bash
python main.py --date 2026-12-20 --dry-run    # read the stores, print only
python main.py --date 2026-12-01 --days 19    # several days
python main.py --date 2026-12-20              # one day
```

Other options: `--corrections`, `--null-rate`, `--seed`.

## Tests

```bash
python -m unittest
```

Snowpark's local testing mode needs pandas: `pip install "snowflake-snowpark-python[localtest]"`
