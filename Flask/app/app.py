from flask import Flask
from dataclasses import dataclass
from sqlalchemy.engine import Engine


@dataclass
class DatabaseConnection:
    engine: Engine
    username: str
    database: str


database_connection: DatabaseConnection | None = None

app = Flask(__name__)

app.database_connection = None

app.config.from_object("config")

from flask_bootstrap5 import Bootstrap
Bootstrap(app)

from flask_login import LoginManager
login_manager = LoginManager()
login_manager.login_view = "connexion.login"