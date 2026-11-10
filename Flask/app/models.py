from .app import db, login_manager
from flask_login import UserMixin

class User(db.Model, UserMixin):
    Login = db.Column(db.String(50), primary_key=True)
    Password = db.Column(db.String(64))

    def get_id(self):
        return self.Login

@login_manager.user_loader
def load_user(username):
    return db.session.get(User, username)