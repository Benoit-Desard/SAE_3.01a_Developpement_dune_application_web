from flask import Blueprint
organisateur_bp = Blueprint('organisateur', __name__, template_folder='templates')
from . import routes