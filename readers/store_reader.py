"""Reads the stores from the source database."""
from config import REGIONS_TABLE, STORES_TABLE
from generator.stores import Store


def read_stores(session, stores_table=STORES_TABLE, regions_table=REGIONS_TABLE):
    """Return all stores, ordered by STORE_ID. Raises ValueError on bad data."""
    regions = {r["REGION_ID"] for r in session.table(regions_table).select("REGION_ID").collect()}
    stores = [
        Store(r["REGION_ID"], r["STORE_ID"], r["BASE_AMOUNT"], r["OPENED_ON"])
        for r in session.table(stores_table).collect()
    ]
    # Snowflake does not enforce primary and foreign keys, so check them here
    if not stores:
        raise ValueError(f"{stores_table} is empty")
    ids = [s.store_id for s in stores]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise ValueError(f"Duplicate STORE_ID in {stores_table}: {', '.join(duplicates)}")
    orphans = sorted(s.store_id for s in stores if s.region_id not in regions)
    if orphans:
        raise ValueError(f"Stores whose region is not in {regions_table}: {', '.join(orphans)}")
    return sorted(stores, key=lambda s: s.store_id)
