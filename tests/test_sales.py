import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal

from generator.sales import corrections, new_sales
from generator.stores import Store
from tests.sample import STORES

DAY = date(2026, 12, 20)


class SalesTest(unittest.TestCase):
    def test_same_seed_same_rows(self):
        self.assertEqual(new_sales(STORES, DAY, 42, 0.5), new_sales(STORES, DAY, 42, 0.5))
        self.assertEqual(corrections(STORES, DAY, 42, 3), corrections(STORES, DAY, 42, 3))
        self.assertNotEqual(new_sales(STORES, DAY, 42, 0), new_sales(STORES, DAY, 43, 0))

    def test_one_row_per_store(self):
        self.assertEqual([r.store_id for r in new_sales(STORES, DAY, 42, 0)], [s.store_id for s in STORES])

    def test_created_after_22_on_the_previous_day(self):
        for back in range(60):
            day = DAY - timedelta(days=back)
            midnight = datetime(day.year, day.month, day.day)
            rows = new_sales(STORES, day, 42, 0)
            self.assertEqual(len({r.created_at for r in rows}), 1)
            for r in rows:
                self.assertTrue(midnight - timedelta(hours=2) < r.created_at < midnight)
                self.assertEqual(r.updated_at, r.created_at)

    def test_null_rate(self):
        self.assertTrue(all(r.amount is None for r in new_sales(STORES, DAY, 42, 1)))
        self.assertTrue(all(r.amount is not None for r in new_sales(STORES, DAY, 42, 0)))

    def test_corrections_change_earlier_rows(self):
        for c in corrections(STORES, DAY, 42, 10):
            original = next(r for r in new_sales(STORES, c.business_date, 42, 0) if r.store_id == c.store_id)
            self.assertTrue(DAY - timedelta(days=7) <= c.business_date < DAY)
            self.assertNotEqual(c.amount, original.amount)
            self.assertEqual(c.created_at, new_sales(STORES, DAY, 42, 0)[0].created_at)
            self.assertEqual(c.updated_at, c.created_at)
            self.assertGreater(c.created_at, original.created_at)

    def test_added_store_does_not_change_earlier_days(self):
        more = STORES + [Store("EGE", "AYDIN", Decimal("8000"), DAY)]
        for back in range(10):
            day = DAY - timedelta(days=back)
            self.assertEqual(new_sales(more, day, 42, 0), new_sales(STORES, day, 42, 0))
            self.assertEqual(corrections(more, day, 42, 3), corrections(STORES, day, 42, 3))

    def test_first_row_is_the_day_after_opening(self):
        aydin = [Store("EGE", "AYDIN", Decimal("8000"), DAY)]
        day1, day2 = DAY + timedelta(days=1), DAY + timedelta(days=2)
        self.assertEqual(new_sales(aydin, DAY, 42, 0), [])
        self.assertEqual(len(new_sales(aydin, day1, 42, 0)), 1)
        self.assertEqual(corrections(aydin, day1, 42, 10), [])
        self.assertEqual([c.business_date for c in corrections(aydin, day2, 42, 10)], [day1])


if __name__ == "__main__":
    unittest.main()
