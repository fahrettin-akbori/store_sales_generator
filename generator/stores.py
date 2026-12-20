"""A store as the generator sees it. The list itself is in the STORES table."""
from datetime import date
from decimal import Decimal
from typing import NamedTuple


class Store(NamedTuple):
    region_id: str
    store_id: str
    base_amount: Decimal
    opened_on: date
