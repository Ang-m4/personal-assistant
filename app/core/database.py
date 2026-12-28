from typing import Any

import certifi
from aurora_dsql_sqlalchemy import create_dsql_engine
from sqlalchemy import Engine, create_engine, make_url

from app.core.settings import settings

POOL_OPTIONS: dict[str, Any] = {"pool_pre_ping": True, "pool_recycle": 50 * 60}


def create_database_engine(database_url: str) -> Engine:
    url = make_url(database_url)
    if url.get_backend_name() == "auroradsql":
        return create_dsql_engine(
            **url.translate_connect_args(username="user", database="dbname"),
            sslrootcert=certifi.where(),
            **POOL_OPTIONS,
        )
    return create_engine(url, **POOL_OPTIONS)


engine = create_database_engine(settings.database_url)
