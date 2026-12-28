from psycopg import Connection


def test_local_database_matches_aurora_dsql(connection: Connection) -> None:
    database = connection.execute(
        """
        SELECT
            current_setting('server_version_num')::int / 10000,
            pg_encoding_to_char(encoding),
            datcollate
        FROM pg_database
        WHERE datname = current_database()
        """
    ).fetchone()

    assert database == (16, "UTF8", "C")
