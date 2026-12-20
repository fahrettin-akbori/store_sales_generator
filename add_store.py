"""Add a store to the source database.

Usage (from the project root):
    python add_store.py --store-id AYDIN --store-name "Aydın" --region-id EGE --base-amount 8500

A new region also needs --region-name:
    python add_store.py --store-id TRABZON --store-name "Trabzon" --region-id KARADENIZ \
        --region-name "Karadeniz" --base-amount 9000 --opened-on 2026-12-21
"""
import argparse
import re
import sys
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from generator.stores import Store
from session import create_session
from writers.store_writer import add_store


def identifier(text):
    # No automatic upper-casing: Turkish i/ı would give the wrong letter
    if not re.fullmatch(r"[A-Z0-9_]{1,50}", text):
        raise argparse.ArgumentTypeError(f"{text!r}: use only A-Z, 0-9 and _, at most 50 characters")
    return text


def name(text):
    text = text.strip()
    if not 1 <= len(text) <= 100:
        raise argparse.ArgumentTypeError("must be 1 to 100 characters")
    return text


def amount(text):
    try:
        value = Decimal(text)
        valid = value.is_finite() and 0 < value <= 1_000_000_000 and value == round(value, 2)
    except InvalidOperation:
        valid = False
    if not valid:
        raise argparse.ArgumentTypeError(f"{text!r}: use a positive number with at most 2 decimals, e.g. 8500")
    return value


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Add a store")
    parser.add_argument("--store-id", type=identifier, required=True)
    parser.add_argument("--store-name", type=name, required=True)
    parser.add_argument("--region-id", type=identifier, required=True)
    parser.add_argument("--region-name", type=name, help="only used when the region is new")
    parser.add_argument("--base-amount", type=amount, required=True, help="lowest daily sales")
    parser.add_argument("--opened-on", type=date.fromisoformat, default=date.today(), help="YYYY-MM-DD, default today")
    return parser.parse_args(argv)


def main():
    args = parse_args()
    store = Store(args.region_id, args.store_id, args.base_amount, args.opened_on)
    session = create_session()
    try:
        new_region = add_store(session, store, args.store_name, args.region_name)
    except ValueError as error:
        sys.exit(f"Error: {error}")
    finally:
        session.close()
    if new_region:
        print(f"Region {store.region_id} added")
    print(f"Store {store.store_id} added to {store.region_id}, first BUSINESS_DATE is {store.opened_on + timedelta(days=1)}")


if __name__ == "__main__":
    main()
