"""Runs add_store in Snowpark's local testing mode; no Snowflake connection."""
import contextlib
import io
import unittest
from datetime import date
from decimal import Decimal

from snowflake.snowpark import Session

from add_store import parse_args
from generator.stores import Store
from readers.store_reader import read_stores
from writers.store_writer import REGION_SCHEMA, STORE_SCHEMA, add_store

DAY = date(2026, 12, 20)
TABLES = {"stores_table": "STORES_T", "regions_table": "REGIONS_T"}
BURSA = Store("MARMARA", "BURSA", Decimal("11000.00"), DAY)
AYDIN = Store("EGE", "AYDIN", Decimal("8500.00"), DAY)


class AddStoreTest(unittest.TestCase):
    def setUp(self):
        self.session = Session.builder.config("local_testing", True).create()
        self.session.create_dataframe([("MARMARA", "Marmara")], schema=REGION_SCHEMA).write.mode("overwrite").save_as_table("REGIONS_T")
        self.session.create_dataframe([("BURSA", "MARMARA", "Bursa", Decimal("11000"), DAY)], schema=STORE_SCHEMA).write.mode("overwrite").save_as_table("STORES_T")

    def tearDown(self):
        self.session.close()

    def stores(self):
        return read_stores(self.session, "STORES_T", "REGIONS_T")

    def test_existing_region(self):
        yalova = Store("MARMARA", "YALOVA", Decimal("7000.00"), DAY)
        self.assertFalse(add_store(self.session, yalova, "Yalova", **TABLES))
        self.assertEqual(self.stores(), [BURSA, yalova])

    def test_new_region(self):
        self.assertTrue(add_store(self.session, AYDIN, "Aydın", "Ege", **TABLES))
        self.assertEqual(self.stores(), [AYDIN, BURSA])

    def test_errors_write_nothing(self):
        with self.assertRaisesRegex(ValueError, "already exists"):
            add_store(self.session, BURSA, "Bursa", **TABLES)
        with self.assertRaisesRegex(ValueError, "--region-name"):
            add_store(self.session, AYDIN, "Aydın", **TABLES)
        self.assertEqual(self.stores(), [BURSA])
        self.assertEqual(self.session.table("REGIONS_T").count(), 1)


class ArgumentsTest(unittest.TestCase):
    def parse(self, store_id="AYDIN", base_amount="8500"):
        return parse_args(["--store-id", store_id, "--store-name", "Aydın", "--region-id", "EGE", "--base-amount", base_amount])

    def test_valid(self):
        self.assertEqual(self.parse().base_amount, Decimal("8500"))

    def test_invalid(self):
        for bad in ({"store_id": "aydin"}, {"store_id": "İZMİR"}, {"base_amount": "0"},
                    {"base_amount": "abc"}, {"base_amount": "NaN"}, {"base_amount": "1.234"}):
            with self.subTest(bad), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.parse(**bad)


if __name__ == "__main__":
    unittest.main()
