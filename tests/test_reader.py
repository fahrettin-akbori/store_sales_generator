"""Runs the reader in Snowpark's local testing mode; no Snowflake connection."""
import unittest
from datetime import date
from decimal import Decimal

from snowflake.snowpark import Session
from snowflake.snowpark.types import DateType, DecimalType, StringType, StructField, StructType

from generator.stores import Store
from readers.store_reader import read_stores

STORES_SCHEMA = StructType([
    StructField("STORE_ID", StringType()),
    StructField("REGION_ID", StringType()),
    StructField("STORE_NAME", StringType()),
    StructField("BASE_AMOUNT", DecimalType(12, 2)),
    StructField("OPENED_ON", DateType()),
])
OPENED = date(2026, 1, 1)
IZMIR = ("IZMIR", "EGE", "İzmir", Decimal("10000.00"), OPENED)
BURSA = ("BURSA", "MARMARA", "Bursa", Decimal("11000.00"), OPENED)


class ReaderTest(unittest.TestCase):
    def setUp(self):
        self.session = Session.builder.config("local_testing", True).create()

    def tearDown(self):
        self.session.close()

    def read(self, stores, regions):
        self.session.create_dataframe(stores, schema=STORES_SCHEMA).write.mode("overwrite").save_as_table("STORES_T")
        self.session.create_dataframe([[r] for r in regions], schema=["REGION_ID"]).write.mode("overwrite").save_as_table("REGIONS_T")
        return read_stores(self.session, "STORES_T", "REGIONS_T")

    def test_reads_in_store_order(self):
        self.assertEqual(self.read([IZMIR, BURSA], ["EGE", "MARMARA"]), [
            Store("MARMARA", "BURSA", Decimal("11000.00"), OPENED),
            Store("EGE", "IZMIR", Decimal("10000.00"), OPENED),
        ])

    def test_bad_data_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "region is not in"):
            self.read([IZMIR, BURSA], ["EGE"])
        with self.assertRaisesRegex(ValueError, "Duplicate STORE_ID"):
            self.read([IZMIR, IZMIR], ["EGE"])
        with self.assertRaisesRegex(ValueError, "is empty"):
            self.read([], ["EGE"])


if __name__ == "__main__":
    unittest.main()
