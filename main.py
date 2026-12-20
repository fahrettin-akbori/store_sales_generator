"""Generate store sales and write them to the source table.

Usage (from the project root):
    python main.py --date 2026-12-20 --dry-run     read the stores, print only
    python main.py --date 2026-12-20               one day
    python main.py --date 2026-12-01 --days 19     19 days, starting on --date
"""
import argparse
from datetime import date, timedelta

from config import DEFAULT_CORRECTIONS, DEFAULT_NULL_RATE, DEFAULT_SEED, TARGET_TABLE
from generator.sales import corrections, new_sales
from readers.store_reader import read_stores
from session import create_session
from writers.snowflake_writer import insert_corrections, insert_new


def parse_args():
    parser = argparse.ArgumentParser(description="Generate store sales")
    parser.add_argument("--date", type=date.fromisoformat, required=True, help="first day, YYYY-MM-DD")
    parser.add_argument("--days", type=int, default=1, help="number of days")
    parser.add_argument("--corrections", type=int, default=DEFAULT_CORRECTIONS, help="earlier rows corrected per day")
    parser.add_argument("--null-rate", type=float, default=DEFAULT_NULL_RATE, help="share of new rows with no amount, 0 to 1")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--dry-run", action="store_true", help="print the rows, write nothing")
    args = parser.parse_args()
    if args.days < 1 or args.corrections < 0 or not 0 <= args.null_rate <= 1:
        parser.error("--days must be at least 1, --corrections at least 0, --null-rate between 0 and 1")
    return args


def print_rows(label, rows):
    for r in rows:
        print(f"  {label:<10} {r.region_id:<8} {r.store_id:<9} {r.business_date} "
              f"{str(r.amount):>9}  created {r.created_at}  updated {r.updated_at}")


def main():
    args = parse_args()
    session = create_session()
    try:
        stores = read_stores(session)
        for offset in range(args.days):
            day = args.date + timedelta(days=offset)
            new = new_sales(stores, day, args.seed, args.null_rate)
            changed = corrections(stores, day, args.seed, args.corrections)
            if args.dry_run:
                print(day)
                print_rows("NEW", new)
                print_rows("CORRECTION", changed)
            else:
                inserted = insert_new(session, new)
                corrected = insert_corrections(session, changed)
                print(f"{day}: {inserted} new rows and {corrected} corrections added to {TARGET_TABLE}")
    finally:
        session.close()


if __name__ == "__main__":
    main()
