from sqlalchemy import text

from app.core.database import engine


def require_database() -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
