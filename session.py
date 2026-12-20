import os

from snowflake.snowpark import Session

from config import DEFAULT_CONNECTION


def create_session():
    name = os.getenv("SNOWFLAKE_CONNECTION", DEFAULT_CONNECTION)
    return Session.builder.config("connection_name", name).create()
