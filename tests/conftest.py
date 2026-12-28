import os
from collections.abc import Iterator

import psycopg
import pytest
from psycopg import Connection, sql

LOCAL_SERVER = "hostaddr=127.0.0.1 port=5432 user=postgres"
TEST_DATABASE = "personal_assistant_test"

os.environ["TIME_ZONE"] = "UTC"
os.environ["DATABASE_URL"] = (
    f"postgresql+psycopg://postgres@127.0.0.1:5432/{TEST_DATABASE}"
)


@pytest.fixture(scope="session")
def database() -> None:
    name = sql.Identifier(TEST_DATABASE)
    with psycopg.connect(LOCAL_SERVER, dbname="postgres", autocommit=True) as server:
        server.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(name))
        server.execute(sql.SQL("CREATE DATABASE {}").format(name))


@pytest.fixture
def connection(database: None) -> Iterator[Connection]:
    with psycopg.connect(
        LOCAL_SERVER, dbname=TEST_DATABASE, autocommit=True
    ) as connection:
        yield connection


@pytest.fixture(autouse=True)
def empty_tables(connection: Connection) -> None:
    tables = connection.execute(
        "SELECT tablename FROM pg_tables WHERE schemaname = 'public'"
    ).fetchall()
    if tables:
        names = sql.SQL(", ").join(sql.Identifier(table) for (table,) in tables)
        connection.execute(sql.SQL("TRUNCATE {}").format(names))
