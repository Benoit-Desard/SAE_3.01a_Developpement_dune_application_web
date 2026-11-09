from flask import current_app, flash, redirect, render_template, request, url_for
from .. import app
from . import menu_bp

@menu_bp.route('/')
@menu_bp.route('/menu/')
def menu():
    return render_template("menu.html",
                           title="Menu")