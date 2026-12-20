"""Writes generated rows to the Snowflake source table. Safe to re-run."""
from snowflake.snowpark.functions import col, lit, when_not_matched
from snowflake.snowpark.types import (
    DateType, DecimalType, StringType, StructField, StructType,
    TimestampTimeZone, TimestampType,
)

from config import TARGET_TABLE

SCHEMA = StructType([
    StructField("REGION_ID", StringType()),
    StructField("STORE_ID", StringType()),
    StructField("BUSINESS_DATE", DateType()),
    StructField("AMOUNT", DecimalType(12, 2)),
    StructField("CREATED_AT", TimestampType(TimestampTimeZone.NTZ)),
    StructField("UPDATED_AT", TimestampType(TimestampTimeZone.NTZ)),
])
COLUMNS = SCHEMA.names


def _same_row(target, source):
    return (
        (target["REGION_ID"] == source["REGION_ID"])
        & (target["STORE_ID"] == source["STORE_ID"])
        & (target["BUSINESS_DATE"] == source["BUSINESS_DATE"])
    )


def insert_new(session, rows, table=TARGET_TABLE):
    """Insert the first row per store and day; days already in the table are left alone."""
    if not rows:
        return 0
    source = session.create_dataframe([tuple(r) for r in rows], schema=SCHEMA)
    target = session.table(table)
    result = target.merge(source, _same_row(target, source), [
        when_not_matched().insert({c: source[c] for c in COLUMNS}),
    ])
    return result.rows_inserted


def insert_corrections(session, rows, table=TARGET_TABLE):
    """Add each correction as a new row; the old row stays as it is.

    Skips corrections of rows that are not in the table, and corrections already added.
    """
    if not rows:
        return 0
    target = session.table(table)
    # Look up the existing rows first: Snowflake rejects a merge whose source is joined to its own target
    first_day = min(r.business_date for r in rows)
    existing = {
        tuple(r) for r in target.filter(col("BUSINESS_DATE") >= lit(first_day))
        .select("REGION_ID", "STORE_ID", "BUSINESS_DATE").collect()
    }
    rows = [r for r in rows if (r.region_id, r.store_id, r.business_date) in existing]
    if not rows:
        return 0
    source = session.create_dataframe([tuple(r) for r in rows], schema=SCHEMA)
    same_version = _same_row(target, source) & (target["UPDATED_AT"] == source["UPDATED_AT"])
    result = target.merge(source, same_version, [
        when_not_matched().insert({c: source[c] for c in COLUMNS}),
    ])
    return result.rows_inserted
