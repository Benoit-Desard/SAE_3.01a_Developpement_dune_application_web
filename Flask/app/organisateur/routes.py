from functools import wraps
from flask import render_template, request, redirect, url_for, session, flash
from flask_login import current_user, login_required
from . import organisateur_bp
from app.models import Festival, Organiser
from app import db

def organisateur_ou_admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        #if not current_user.is_authenticated:
        #    return redirect(url_for('auth.connexion'))
        #
        #role_nom = current_user.enroler.nom_role if current_user.enroler else ""
        #est_organisateur_bd = Organiser.query.filter_by(email_user=current_user.email_user).first() is not None
        #
        #if role_nom in ['Organisateur', 'Admin', 'Administrateur'] or est_organisateur_bd:
            return f(*args, **kwargs)
        
        #flash("Accès restreint aux organisateurs et administrateurs.", "danger")
        #return redirect(url_for('auth.connexion'))
    return decorated_function


@organisateur_bp.route('/organisateur/')
@organisateur_bp.route('/organisateur/accueil/')
@organisateur_ou_admin_required
def organisateur_accueil():
    festivals_organisateur = (
        db.session.query(Festival)
        .join(Organiser)
        .filter(Organiser.email_user == current_user.email_user)
        .all()
    )
    
    id_festival_actif = session.get('id_festival_actif')
    festival_actuel = None
    if id_festival_actif:
        festival_actuel = db.session.get(Festival, id_festival_actif)

    return render_template(
        "organisateur.html", 
        title="Administration des Organisateurs",
        festivals_organisateur=festivals_organisateur,
        festival_actuel=festival_actuel
    )

@organisateur_bp.route('/organisateur/changer-festival/', methods=['POST'])
@organisateur_ou_admin_required
def changer_festival():
    id_festival = request.form.get('id_festival')
    if id_festival:
        session['id_festival_actif'] = int(id_festival)
    return redirect(url_for('organisateur.organisateur_accueil'))

@organisateur_bp.route('/organisateur/billets/')
@organisateur_ou_admin_required
def organisateur_billets():
    festival_actuel = db.session.get(Festival, session.get('id_festival_actif')) if session.get('id_festival_actif') else None
    return render_template("billets.html", title="Administration des billets", festival_actuel=festival_actuel)

@organisateur_bp.route('/organisateur/hebergements/')
@organisateur_ou_admin_required
def organisateur_hebergements():
    festival_actuel = db.session.get(Festival, session.get('id_festival_actif')) if session.get('id_festival_actif') else None
    return render_template("hebergements.html", title="Administration des hébergements", festival_actuel=festival_actuel)

@organisateur_bp.route('/organisateur/planning/')
@organisateur_ou_admin_required
def organisateur_planning():
    festival_actuel = db.session.get(Festival, session.get('id_festival_actif')) if session.get('id_festival_actif') else None
    return render_template("planning.html", title="Administration du planning", festival_actuel=festival_actuel)

@organisateur_bp.route('/organisateur/evenements/')
@organisateur_ou_admin_required
def organisateur_evenements():
    festival_actuel = db.session.get(Festival, session.get('id_festival_actif')) if session.get('id_festival_actif') else None
    return render_template("evenements.html", title="Administration des Événements", festival_actuel=festival_actuel)

@organisateur_bp.route('/organisateur/groupes/')
@organisateur_ou_admin_required
def organisateur_groupes():
    festival_actuel = db.session.get(Festival, session.get('id_festival_actif')) if session.get('id_festival_actif') else None
    return render_template("groupes.html", title="Administration des Groupes", festival_actuel=festival_actuel)

@organisateur_bp.route('/organisateur/compte/')
@organisateur_ou_admin_required
def organisateur_compte():
    festival_actuel = db.session.get(Festival, session.get('id_festival_actif')) if session.get('id_festival_actif') else None
    return render_template("compteOrganisateur.html", title="Administration du compte", festival_actuel=festival_actuel)
