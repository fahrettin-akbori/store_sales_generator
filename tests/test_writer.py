"""Runs the writer in Snowpark's local testing mode; no Snowflake connection."""
import unittest
from datetime import date

from snowflake.snowpark import Session

from generator.sales import corrections, new_sales
from tests.sample import STORES
from writers.snowflake_writer import SCHEMA, insert_corrections, insert_new

TABLE = "SALES_TEST"


class WriterTest(unittest.TestCase):
    def setUp(self):
        self.session = Session.builder.config("local_testing", True).create()
        self.session.create_dataframe([], schema=SCHEMA).write.mode("overwrite").save_as_table(TABLE)

    def tearDown(self):
        self.session.close()

    def rows(self):
        return sorted(map(tuple, self.session.table(TABLE).collect()), key=str)

    def run_day(self, day):
        return (insert_new(self.session, new_sales(STORES, day, 42, 0), TABLE),
                insert_corrections(self.session, corrections(STORES, day, 42, 35), TABLE))

    def test_insert_correct_and_rerun(self):
        day1, day2, day3 = (date(2026, 12, d) for d in (1, 2, 3))
        self.assertEqual(self.run_day(day1), (3, 0))
        self.assertEqual(self.run_day(day2), (3, 3))
        self.assertEqual(self.run_day(day3), (3, 6))
        before = self.rows()
        self.assertEqual(len(before), 18)
        # The original rows are still there, unchanged
        for day in (day1, day2, day3):
            for row in new_sales(STORES, day, 42, 0):
                self.assertIn(tuple(row), before)
        # Re-running an earlier day adds nothing
        self.assertEqual(self.run_day(day2), (0, 0))
        self.assertEqual(self.rows(), before)


if __name__ == "__main__":
    unittest.main()
