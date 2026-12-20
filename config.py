"""Settings for the generator."""

DEFAULT_CONNECTION = "stores_dw"  # section of ~/.snowflake/connections.toml
REGIONS_TABLE = "STORES_SOURCE.PUBLIC.REGIONS"
STORES_TABLE = "STORES_SOURCE.PUBLIC.STORES"
TARGET_TABLE = "STORES_SOURCE.PUBLIC.SALES"

DEFAULT_SEED = 42
DEFAULT_CORRECTIONS = 2     # earlier rows corrected per day
DEFAULT_NULL_RATE = 0.02    # share of new rows with no amount
CORRECTION_WINDOW_DAYS = 7  # how far back a correction can go
