from flask import Blueprint
favoris_bp = Blueprint('fav', __name__, template_folder='templates')
from . import routes