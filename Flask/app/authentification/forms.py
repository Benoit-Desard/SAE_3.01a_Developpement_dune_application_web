from hashlib import sha256
from flask_wtf import FlaskForm
from wtforms import HiddenField, PasswordField, StringField, BooleanField
from wtforms.validators import DataRequired, EqualTo
from ..models import load_user

class LoginForm(FlaskForm):
    email_user = StringField("Adresse e-mail", validators=[DataRequired()])
    mdp_user = PasswordField("Mot de passe", validators=[DataRequired()])
    souvenirUser = BooleanField("Se souvenir de moi")
    next = HiddenField()

    def get_authenticated_user(self):
        user = load_user(self.email_user.data)
        if user is None:
            return None

        password_hash = sha256(self.mdp_user.data.encode()).hexdigest()
        return user if password_hash == user.mdp_user else None


class RegistrationForm(FlaskForm):
    email_user = StringField("Adresse e-mail", validators=[DataRequired()])
    mdp_user = PasswordField("Mot de passe", validators=[DataRequired()])
    mdp_confirmation = PasswordField(
        "Confirmer le mot de passe",
        validators=[
            DataRequired(),
            EqualTo("mdp_user", message="Les mots de passe doivent être identiques."),
        ],
    )


class ChangePasswordForm(FlaskForm):
    email_user = StringField("Adresse e-mail", validators=[DataRequired()])
    current_mdp_user = PasswordField(
        "Mot de passe actuel", validators=[DataRequired()]
    )
    new_mdp_user = PasswordField(
        "Nouveau mot de passe", validators=[DataRequired()]
    )
    new_mdp_confirmation = PasswordField(
        "Confirmer le nouveau mot de passe",
        validators=[
            DataRequired(),
            EqualTo(
                "new_mdp_user",
                message="Les mots de passe doivent être identiques.",
            ),
        ],
    )