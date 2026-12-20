# store_sales_generator

Plays the role of the source system for [store_sales_pipeline](https://github.com/fahrettin-akbori/store_sales_pipeline): generates daily store sales and writes them to `STORES_SOURCE.PUBLIC.SALES`.

For each day it creates:

- one new row per open store (a few with a NULL amount)
- corrections: earlier rows, up to 7 days back, added again as a new row with a new amount; the old row is kept

`BUSINESS_DATE` is the processing day: the pipeline loads the row that morning. `CREATED_AT` is when the row was generated: after 22:00 and before midnight on the day before the run date (`--date`). `UPDATED_AT` is always the same as `CREATED_AT`.

A corrected day therefore has several rows, and the one with the latest `UPDATED_AT` has the current amount. For example, a correction made by the run for 20 December:

| BUSINESS_DATE | AMOUNT | CREATED_AT | UPDATED_AT |
|---|---|---|---|
| 2026-12-13 | 12000.00 | 2026-12-12 23:18:30 | 2026-12-12 23:18:30 |
| 2026-12-13 | 13500.00 | 2026-12-19 22:06:18 | 2026-12-19 22:06:18 |

The stores come from the `STORES` table, and each store belongs to a row in `REGIONS`. A store's first `BUSINESS_DATE` is the day after its `OPENED_ON` date, because the rows are created the evening before.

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

## Adding a store

```bash
# In an existing region
python add_store.py --store-id AYDIN --store-name "Aydın" --region-id EGE --base-amount 8500

# Together with a new region
python add_store.py --store-id TRABZON --store-name "Trabzon" --region-id KARADENIZ \
    --region-name "Karadeniz" --base-amount 9000 --opened-on 2026-12-21
```

- If the store already exists, or the region is new and `--region-name` is missing, the script stops with an error and writes nothing.
- IDs can only contain `A-Z`, `0-9` and `_`. `İZMİR` and `aydin` are rejected.
- `--base-amount` is the lowest daily sales; the generator adds up to 3,999.99 to it.
- `--opened-on` defaults to today. For a date in the past, run `main.py` again from the day after it to create the missing sales.

## Tests

```bash
python -m unittest
```

Snowpark's local testing mode needs pandas: `pip install "snowflake-snowpark-python[localtest]"`
