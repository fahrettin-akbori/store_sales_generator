"""Writes generated rows to the Snowflake source table. Safe to re-run."""
from snowflake.snowpark.functions import when_matched, when_not_matched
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
    """Insert rows that are not in the table yet; existing rows are left alone."""
    if not rows:
        return 0
    source = session.create_dataframe([tuple(r) for r in rows], schema=SCHEMA)
    target = session.table(table)
    result = target.merge(source, _same_row(target, source), [
        when_not_matched().insert({c: source[c] for c in COLUMNS}),
    ])
    return result.rows_inserted


def apply_corrections(session, rows, table=TARGET_TABLE):
    """Update existing rows, but never replace a newer correction with an older one."""
    if not rows:
        return 0
    source = session.create_dataframe([tuple(r) for r in rows], schema=SCHEMA)
    target = session.table(table)
    result = target.merge(source, _same_row(target, source), [
        when_matched(target["UPDATED_AT"] < source["UPDATED_AT"]).update({
            "AMOUNT": source["AMOUNT"],
            "UPDATED_AT": source["UPDATED_AT"],
        }),
    ])
    return result.rows_updated
