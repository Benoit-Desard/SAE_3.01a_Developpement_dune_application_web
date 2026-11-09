from dataclasses import dataclass

from flask import session
from flask_login import UserMixin
from sqlalchemy.exc import SQLAlchemyError

from . import app
from .app import login_manager
from .database import connect_database


@dataclass
class DatabaseUser(UserMixin):
    username: str
    database: str

    def get_id(self):
        return self.username


@login_manager.user_loader
def load_user(connection_id):
    connection = app.database_connection
    if connection is None:
        credentials = session.get("database_credentials")
        if not isinstance(credentials, (list, tuple)) or len(credentials) != 3:
            return None

        username, password, database = credentials
        try:
            connection = connect_database(username, password, database)
        except SQLAlchemyError:
            session.pop("database_credentials", None)
            return None

        app.database_connection = connection

    return DatabaseUser(
        username=connection.username,
        database=connection.database,
    )
