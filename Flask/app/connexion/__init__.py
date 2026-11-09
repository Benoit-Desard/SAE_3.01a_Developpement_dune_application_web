from flask import Blueprint
connexion_bp = Blueprint('connexion', __name__, template_folder='templates')
from . import routes