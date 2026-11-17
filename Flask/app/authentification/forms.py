from hashlib import sha256
from flask_wtf import FlaskForm
from wtforms import HiddenField, PasswordField, StringField
from wtforms.validators import DataRequired, EqualTo
from ..models import load_user

class LoginForm(FlaskForm):
    Login = StringField("Identifiant")
    Password = PasswordField("Mot de passe")
    next = HiddenField()

    def get_authenticated_user(self):
        user = load_user(self.Login.data)
        if user is None:
            return None

        password_hash = sha256(self.Password.data.encode()).hexdigest()
        return user if password_hash == user.mdp_user else None


class RegistrationForm(FlaskForm):
    Login = StringField("Identifiant", validators=[DataRequired()])
    Password = PasswordField("Mot de passe", validators=[DataRequired()])
    PasswordConfirmation = PasswordField(
        "Confirmer le mot de passe",
        validators=[DataRequired(), EqualTo("Password", message="Les mots de passe doivent être identiques.")],
    )


class ChangePasswordForm(FlaskForm):
    Login = StringField("Identifiant", validators=[DataRequired()])
    CurrentPassword = PasswordField(
        "Mot de passe actuel", validators=[DataRequired()]
    )
    NewPassword = PasswordField(
        "Nouveau mot de passe", validators=[DataRequired()]
    )
    NewPasswordConfirmation = PasswordField(
        "Confirmer le nouveau mot de passe",
        validators=[
            DataRequired(),
            EqualTo(
                "NewPassword",
                message="Les mots de passe doivent être identiques.",
            ),
        ],
    )