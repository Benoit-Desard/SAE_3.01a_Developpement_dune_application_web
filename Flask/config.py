import os
from datetime import timedelta
basedir = os.path.abspath(os.path.dirname(__file__))

SECRET_KEY = "'XP`B.6Jg71:j5iK\a*\ral\r58z;'"
BOOTSTRAP_SERVE_LOCAL = True
SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'monApp.db')

REMEMBER_COOKIE_DURATION = timedelta(days=31)