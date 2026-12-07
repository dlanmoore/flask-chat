from flask_login import UserMixin

from .extensions import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class User(db.Model, UserMixin):
    """
    Represents a registered user in the database.

    Attributes:
        id (int): Primary key identifier for the user.
        username (str): Unique username (max 20 characters, required).
        password (str): Hashed password string (max 256 characters, required).
    """
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
