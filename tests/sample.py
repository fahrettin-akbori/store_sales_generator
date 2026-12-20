"""Fixed stores for the tests."""
from datetime import date
from decimal import Decimal

from generator.stores import Store

OPENED = date(2026, 1, 1)
STORES = [
    Store("AKDENIZ", "ANTALYA", Decimal("9000"), OPENED),
    Store("MARMARA", "BURSA", Decimal("11000"), OPENED),
    Store("EGE", "IZMIR", Decimal("10000"), OPENED),
]
