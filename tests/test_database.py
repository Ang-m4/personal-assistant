from psycopg import Connection
from sqlalchemy import text

from app.core.database import engine


def test_local_database_matches_aurora_dsql(connection: Connection) -> None:
    database = connection.execute(
        """
        SELECT
            current_setting('server_version_num')::int / 10000,
            pg_encoding_to_char(encoding),
            datcollate,
            current_setting('default_transaction_isolation')
        FROM pg_database
        WHERE datname = current_database()
        """
    ).fetchone()

    assert database == (16, "UTF8", "C", "repeatable read")


def test_connection_is_replaced_after_the_server_closes_it(
    connection: Connection,
) -> None:
    with engine.connect() as first:
        process_id = first.scalar(text("SELECT pg_backend_pid()"))
    connection.execute("SELECT pg_terminate_backend(%s, 5000)", [process_id])

    with engine.connect() as second:
        assert second.scalar(text("SELECT 1")) == 1
