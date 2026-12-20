"""Generates sales rows. The same stores, seed and date always give the same rows."""
import random
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from typing import NamedTuple, Optional

from config import CORRECTION_WINDOW_DAYS


class Sale(NamedTuple):
    region_id: str
    store_id: str
    business_date: date
    amount: Optional[Decimal]
    created_at: datetime
    updated_at: datetime


def _rng(*parts):
    # A separate generator per purpose, so one setting does not shift the others
    return random.Random("|".join(str(p) for p in parts))


def _extracted_at(day, seed):
    """When the run for `day` took its data: the evening before, after 22:00 and before midnight."""
    seconds = _rng(seed, "extracted", day).randint(1, 7199)
    return datetime.combine(day - timedelta(days=1), time(22)) + timedelta(seconds=seconds)


def _amount(store, day, seed):
    # Base amount plus a variation between 0 and 3,999.99
    cents = _rng(seed, "amount", store.store_id, day).randrange(400_000)
    return (Decimal(store.base_amount) + Decimal(cents) / 100).quantize(Decimal("0.01"))


def new_sales(stores, day, seed, null_rate):
    """One row per store for the day, starting the day after it opened.

    Some amounts are None (not reported yet).
    """
    extracted = _extracted_at(day, seed)
    rows = []
    for store in stores:
        # Rows are created the evening before `day`, so the store must be open by then
        if day <= store.opened_on:
            continue
        missing = _rng(seed, "null", store.store_id, day).random() < null_rate
        amount = None if missing else _amount(store, day, seed)
        rows.append(Sale(store.region_id, store.store_id, day, amount, extracted, extracted))
    return rows


def corrections(stores, day, seed, count):
    """New versions of rows from the days before `day`, with a new amount.

    CREATED_AT and UPDATED_AT are the time of this run; the old row is kept.
    """
    extracted = _extracted_at(day, seed)
    # Skipping days before opening keeps earlier days unchanged when a store is added
    candidates = [
        (store, day - timedelta(days=back))
        for back in range(1, CORRECTION_WINDOW_DAYS + 1)
        for store in stores
        if day - timedelta(days=back) > store.opened_on
    ]
    rng = _rng(seed, "corrections", day)
    rows = []
    for store, old_day in rng.sample(candidates, min(count, len(candidates))):
        # 1 to 10 percent up or down, never zero, so the amount really changes
        percent = rng.choice([-1, 1]) * rng.randint(1, 10)
        amount = (_amount(store, old_day, seed) * (100 + percent) / 100).quantize(Decimal("0.01"))
        rows.append(Sale(store.region_id, store.store_id, old_day, amount, extracted, extracted))
    return rows
