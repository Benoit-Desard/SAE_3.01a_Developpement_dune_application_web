from flask import Blueprint
groupe_bp = Blueprint('groupe', __name__, template_folder='templates', static_folder='static')
from . import routes