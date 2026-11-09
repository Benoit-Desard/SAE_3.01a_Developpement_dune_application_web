from flask import current_app
from sqlalchemy import URL, create_engine
from sqlalchemy.exc import SQLAlchemyError

from .app import DatabaseConnection


def connect_database(username: str, password: str, database: str) -> DatabaseConnection:
    engine = create_engine(
        URL.create(
            drivername="mysql+pymysql",
            username=username,
            password=password,
            host=current_app.config["DATABASE_HOST"],
            port=current_app.config["DATABASE_PORT"],
            database=database,
        ),
        pool_pre_ping=True,
    )
    try:
        with engine.connect():
            pass
    except SQLAlchemyError:
        engine.dispose()
        raise

    return DatabaseConnection(engine, username, database)


def disconnect_database(connection: DatabaseConnection | None) -> None:
    if connection is not None:
        connection.engine.dispose()
