from flask import Blueprint
administrateur_bp = Blueprint('administrateur', __name__, template_folder='templates', static_folder='static')
from . import routes