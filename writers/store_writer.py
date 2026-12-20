"""Adds stores, and their regions when needed, to the source database."""
from snowflake.snowpark.functions import col
from snowflake.snowpark.types import DateType, DecimalType, StringType, StructField, StructType

from config import REGIONS_TABLE, STORES_TABLE

REGION_SCHEMA = StructType([
    StructField("REGION_ID", StringType()),
    StructField("REGION_NAME", StringType()),
])
STORE_SCHEMA = StructType([
    StructField("STORE_ID", StringType()),
    StructField("REGION_ID", StringType()),
    StructField("STORE_NAME", StringType()),
    StructField("BASE_AMOUNT", DecimalType(12, 2)),
    StructField("OPENED_ON", DateType()),
])


def _exists(session, table, column, value):
    return session.table(table).filter(col(column) == value).count() > 0


def _append(session, table, schema, row):
    session.create_dataframe([row], schema=schema).write.mode("append").save_as_table(table, column_order="name")


def add_store(session, store, store_name, region_name=None,
              stores_table=STORES_TABLE, regions_table=REGIONS_TABLE):
    """Add one store. Returns True if its region was created too.

    Raises ValueError if the store already exists, or if the region is new and
    no region_name is given. Nothing is written in those cases.
    """
    if _exists(session, stores_table, "STORE_ID", store.store_id):
        raise ValueError(f"Store {store.store_id} already exists")
    new_region = not _exists(session, regions_table, "REGION_ID", store.region_id)
    if new_region and not region_name:
        raise ValueError(f"Region {store.region_id} does not exist; give --region-name to create it")

    # Region first, so a store never points to a missing region
    if new_region:
        _append(session, regions_table, REGION_SCHEMA, (store.region_id, region_name))
    _append(session, stores_table, STORE_SCHEMA,
            (store.store_id, store.region_id, store_name, store.base_amount, store.opened_on))
    return new_region
