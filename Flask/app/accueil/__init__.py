from flask import Blueprint
accueil_bp = Blueprint('accueil', __name__, template_folder='templates')
from . import routes